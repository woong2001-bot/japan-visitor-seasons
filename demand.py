from calendar import isleap, monthrange


def monthly_demand(total, year):
    data=total[(total.year==year)&(total.code>0)].copy()
    annual=data[data.month==0].set_index("code").nights
    months=data[data.month>0].copy()
    valid=months.groupby("code").nights.count().eq(12)
    denominator=months.code.map(annual.where(valid & annual.gt(0)))
    days=months.month.map(lambda m:monthrange(year,m)[1])
    months["index"]=months.nights/days/(denominator/(365+isleap(year)))*100
    return months
