"""Informational confirmation using the joint research thresholds."""
from rs15_flow import monthly_changes


def joint_summary(history,ticker,day):
    values=[]
    for n in (3,6):
        result=monthly_changes(history,ticker,day,n)
        if result is None:
            values.append(f"{n}M: data tidak lengkap")
            continue
        end,delta=result
        joint=sum(row[0]>=.05 and row[1]>=.05 for row in delta)
        retail=sum(row[0] for row in delta)
        active=sum(row[1] for row in delta)
        passed=joint>=(n*2+2)//3 and min(retail,active)>=.05*n
        strict=passed and joint==n
        label="KETAT" if strict else "LOLOS" if passed else "BELUM LOLOS"
        values.append(f"{n}M {label} ({joint}/{n} bulan bersamaan; "
                      f"ID {-retail:+.2f} pp, CP+IB+SC {active:+.2f} pp; data {end})")
    return " | ".join(values)
