import pandas as pd 
import matplotlib.pyplot as plt 
import os 

main_dir = os.path.abspath(os.path.dirname(__file__))
file_path = os.path.join(main_dir , 'Companies_information_EDGAR_2025.xlsx')
companies = pd.read_excel(file_path , sheet_name='All information', engine='openpyxl')


for col in ['Business_Check', 'Ethics_Flag']:
    companies[col] = companies[col].fillna('').astype(str).str.strip()


companies['Market_Cap_Cal'] = companies['Shares_Outstanding'] * companies['Close_Price'] / 1_000_000
companies['MarketCap_Diff_Pct'] =( (companies['Market_Cap'] - companies['Market_Cap_Cal'] ).abs() / companies['Market_Cap_Cal']) *100
companies['Debt_Ratio_By_Company'] = (companies['Interest_Bearing_Debt'] / companies['Market_Cap'])* 100
companies['Cash_Ratio_By_Company'] = (companies['Cash_and_Securities']  /  companies['Market_Cap']) * 100
companies['NonMonetary_to_Assets_pct'] = (
    (companies['Total_Assets'] - companies['Cash_and_Securities'] - companies['Receivables'])
    / companies['Total_Assets']
) * 100
companies['Impure_Income_pct'] =  (companies['Interest_Income'] /companies['Total_Revenue']) * 100 
companies['Safe_Debt'] = companies['Debt_Ratio_By_Company'] < 30.00
companies['Safe_Cash'] = companies['Cash_Ratio_By_Company'] < 30.00
companies['NonMonetary_OK'] = companies['NonMonetary_to_Assets_pct'] >= 100 / 3  


Income = companies['Impure_Income_pct']
companies['Income_Status'] = 'Unknown'
companies.loc[Income < 5, 'Income_Status'] = 'Safe'
companies.loc[Income >= 5, 'Income_Status'] = 'Fail'


companies['Debt_margin_pct'] = 30 - companies['Debt_Ratio_By_Company']
companies['Cash_margin_pct'] = 30 - companies['Cash_Ratio_By_Company']
companies['Income_margin_pct'] = 5 - companies['Impure_Income_pct']
companies['NonMonetary_margin_pct'] = companies['NonMonetary_to_Assets_pct'] - 100/3
margin_cols = [
    'Debt_margin_pct',
    'Cash_margin_pct',
    'Income_margin_pct',
    'NonMonetary_margin_pct',
]
companies['Min_margin_pct'] = companies[margin_cols].min(axis=1)


business_fail = companies['Business_Check'].str.startswith('Fail')
ethics_fail = companies['Ethics_Flag'].str.startswith('Fail')
Checks_pass = companies['Business_Check'].str.startswith('Pass') & companies['Ethics_Flag'].str.startswith('Pass')
Uncheck = (companies['Business_Check'] == '') | (companies['Ethics_Flag'] == '')


passes_all = (companies['Safe_Debt'] & companies['Safe_Cash'] & companies['NonMonetary_OK'] &
              (companies['Income_Status'] != 'Fail') & ~business_fail & ~ethics_fail)

pure_companies = (companies['Interest_Bearing_Debt'] == 0) & (companies['Interest_Income'] == 0 ) & Checks_pass

companies['Tier'] = 'Excluded'
companies.loc[passes_all , 'Tier'] = 'B'
companies.loc[passes_all  & pure_companies , 'Tier'] = 'A'
companies.loc[Uncheck , 'Tier'] = 'Unchecked'

companies['Needs_Review'] = (
    (companies['Income_Status'] == 'Unknown')
    |(companies['Business_Check'].str.startswith('Review'))
    |(companies['Ethics_Flag'].str.startswith('Review'))
    |(companies['MarketCap_Diff_Pct'] > 0.1)
)

companies['ROE_pct'] = ((companies['Net_Income'] / companies['Shareholders_Equity']) * 100).round(2)
companies['PE_Ratio'] = (companies['Close_Price'] / companies['EPS_Diluted']).round(2)


companies.to_excel(os.path.join(main_dir, 'Screening_results.xlsx'), index=False)   
risk = pd.read_excel(os.path.join(main_dir, 'risk_summary.xlsx'))
screen = pd.read_excel(os.path.join(main_dir, 'Screening_results.xlsx'))

merged = pd.merge(screen[['Ticker', 'Tier', 'Min_margin_pct', 'Needs_Review' ,'ROE_pct', 'PE_Ratio']], risk, on='Ticker', how='left') 
passed = merged[merged['Tier'].isin(['A', 'B'])].sort_values('Annualized Volatility (%)')
check = pd.merge(screen[['Ticker', 'Tier']], risk, on='Ticker', how='outer', indicator=True)

passed = passed.copy()
passed['ROE_rank'] = passed['ROE_pct'].rank(ascending= False)
passed['PE_rank'] = passed['PE_Ratio'].rank(ascending= True)
passed['Margin_rank'] = passed['Min_margin_pct'].rank(ascending=False)
passed['Vol_rank'] = passed['Annualized Volatility (%)'].rank(ascending=True)

passed['Final_Score'] = (passed['ROE_rank'] + passed['PE_rank'] + passed['Margin_rank'] + passed['Vol_rank']) / 4

passed['Score_margin_x2'] = (passed['ROE_rank'] + passed['PE_rank'] + 2 * passed['Margin_rank'] + passed['Vol_rank']) / 5

print(passed[['Ticker', 'Tier', 'ROE_pct', 'PE_Ratio', 'Final_Score']].sort_values('Final_Score'))
