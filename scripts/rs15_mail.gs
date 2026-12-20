/**
 * Install once on the owner's Google account. This script only transmits email
 * already queued by GitHub Actions; it never evaluates market data.
 * In a standalone project replace the documented sheet ID below.
 */
const SPREADSHEET_ID = 'REPLACE_WITH_TRACKER_ID';
function installMailTrigger() {
  const book = SpreadsheetApp.getActiveSpreadsheet() || SpreadsheetApp.openById(SPREADSHEET_ID);
  PropertiesService.getScriptProperties().setProperty('RS15_SHEET_ID', book.getId());
  const queue = book.getSheetByName('RS15 Email');
  if (!queue || queue.getRange('A1').getValue() !== 'ID') throw Error('Missing queue');
  const recipient = Session.getEffectiveUser().getEmail();
  if (!recipient) throw Error('Cannot determine owner email');
  PropertiesService.getScriptProperties().setProperty('RS15_RECIPIENT', recipient);
  ScriptApp.getProjectTriggers().filter(t => t.getHandlerFunction() === 'deliverRS15')
    .forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('deliverRS15').timeBased().everyMinutes(1).create();
  deliverRS15();
}
function deliverRS15() {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(5000)) return;
  try {
    const recipient = PropertiesService.getScriptProperties().getProperty('RS15_RECIPIENT');
    if (!recipient) throw Error('Run installMailTrigger first');
    const sheet = SpreadsheetApp.openById(PropertiesService.getScriptProperties().getProperty('RS15_SHEET_ID')).getSheetByName('RS15 Email');
    const rows = sheet.getDataRange().getValues();
    const sentIds = new Set(rows.filter(r => ['SENT','SENDING','ERROR'].includes(r[4])).map(r => r[0]));
    for (let i=1; i<rows.length; i++) {
      const [id, created, subject, message, state] = rows[i];
      if (state !== 'QUEUED') continue;
      if (!/^[0-9a-f]{64}$/.test(id) || typeof subject !== 'string' ||
          !/^\[Trading Bot\] (Sinyal (Beli|Jual) [A-Z0-9]{4} di harga Rp\. [0-9.]+,-( \((Stop Loss|Trailing Stop|Risk-Off 2-Day)\))?|Uji koneksi berhasil)$/.test(subject)
          || typeof message !== 'string' || message.length>12000) {
        sheet.getRange(i+1,5,1,3).setValues([['REJECTED','','Invalid alert']]);
        continue;
      }
      if (sentIds.has(id)) {
        sheet.getRange(i+1,5,1,3).setValues([['DUPLICATE','','Already processed']]);
        continue;
      }
      if (subject.includes('Sinyal ') && Date.now()-new Date(created).getTime()>30*60*1000) {
        sheet.getRange(i+1,5,1,3).setValues([['EXPIRED','','Alert older than 30 minutes']]);
        continue;
      }
      if (sheet.getRange(i+1,5).getValue()!=='QUEUED') continue;
      if (MailApp.getRemainingDailyQuota()<1) return;
      // Persist before submission. Uncertain delivery is not retried.
      sheet.getRange(i+1,5).setValue('SENDING');
      SpreadsheetApp.flush();
      sentIds.add(id);
      try {
        MailApp.sendEmail({to:recipient,subject:subject,body:message});
        sheet.getRange(i+1,5,1,3).setValues([['SENT',new Date(),'']]);
      } catch (err) {
        sheet.getRange(i+1,5,1,3).setValues([['ERROR','','Delivery uncertain; inspect Sent before retry']]);
      }
      SpreadsheetApp.flush();
    }
  } finally {
    lock.releaseLock();
  }
}
