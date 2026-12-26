import pandas as pd 
import matplotlib.pyplot as plt 
import os


main_dir = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(main_dir , 'Companies_Information_Stooq.xlsx')
sheet = pd.read_excel(file_path , sheet_name= None , engine='openpyxl')
companies = pd.concat(sheet , names= ['Ticker']).reset_index(level=0)


START_DATE = '2023-10-01'
TRADING_DAYS_PER_YEAR = 252

companies['Date'] = pd.to_datetime(companies['Date'])
companies = companies[companies['Date'] >= START_DATE].sort_values(['Ticker' , 'Date']).reset_index(drop=True)

companies['Daily_Change'] = companies.groupby('Ticker')['Close'].pct_change()
companies['Highest_Price'] = companies.groupby('Ticker')['Close'].cummax()
companies['Drawdown'] = companies['Close'] / companies['Highest_Price'] - 1


Summary = companies.groupby('Ticker').agg(
    Average_Daily_Return = ('Daily_Change' , 'mean'),
    Standard_Deviation = ('Daily_Change' , 'std')
)

Summary['Maximum_Drawdown (%)'] = (companies.groupby('Ticker')['Drawdown'].min()) * 100
Summary['Annualized Volatility (%)'] = (Summary['Standard_Deviation'] * (TRADING_DAYS_PER_YEAR **0.5)) * 100
Summary = Summary.sort_values(['Annualized Volatility (%)'] , ascending= False)


_, axes = plt.subplots(1,2 , figsize = (15,8))
metrics = ['Annualized Volatility (%)','Maximum_Drawdown (%)']
colors = ['black' , 'teal']
for ax , metric , color in zip (axes.flat , metrics , colors):
    ax.bar(Summary.index , Summary[metric] , color = color)
    ax.set_title(metric)
    ax.set_ylabel('(%)')
    ax.tick_params(axis = 'x' , rotation = 45)
    ax.grid(axis = 'y' , linestyle = ('--') , alpha = 0.4)

plt.tight_layout()
plt.savefig(os.path.join(main_dir, 'risk_metrics.png'))
plt.show()


Summary.to_excel(os.path.join(main_dir, 'risk_summary.xlsx'))   
output_path = os.path.join(main_dir , 'companies_stocks_price_Stooq.xlsx')
with pd.ExcelWriter(output_path ,engine='openpyxl' ) as write:
    companies.to_excel(write ,sheet_name='All Information' , index=False) 
    Summary.to_excel(write, sheet_name='Summary & Risk')
    write.sheets['All Information'].freeze_panes = 'A2'





