#!/usr/bin/env python3
"""
Statistical Baseline Analysis Framework
Following SOLID principles and clean code practices
Using advanced statistical methods with proper hypothesis testing
"""

import numpy as np
import pandas as pd
import psycopg2
from psycopg2.extras import RealDictCursor
import json
from scipy import stats
from scipy.stats import shapiro, anderson, jarque_bera, normaltest
from scipy.stats import chi2_contingency, f_oneway, kruskal
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.stattools import adfuller, kpss
import warnings
from datetime import datetime
from pathlib import Path
import logging

warnings.filterwarnings('ignore')
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class StatisticalBaseline:
    """
    Comprehensive statistical baseline analysis
    Single Responsibility: Statistical characterization of data
    """
    
    def __init__(self, db_config):
        self.db_config = db_config
        self.conn = None
        self.results = {}
        
    def connect(self):
        """Establish database connection"""
        try:
            self.conn = psycopg2.connect(**self.db_config, cursor_factory=RealDictCursor)
            logger.info("✅ Connected to database")
            return True
        except Exception as e:
            logger.error(f"❌ Connection failed: {e}")
            return False
    
    def load_data(self):
        """Load transaction data for analysis"""
        query = """
        SELECT 
            pnl_date,
            user_id,
            CAST(amount_gbp AS FLOAT) as amount_gbp,
            account_level_1,
            account_level_2,
            user_type,
            user_plan,
            user_country
        FROM public.transactions
        ORDER BY pnl_date
        """
        
        df = pd.read_sql(query, self.conn)
        # Ensure amount_gbp is numeric
        df['amount_gbp'] = pd.to_numeric(df['amount_gbp'], errors='coerce')
        logger.info(f"✅ Loaded {len(df)} records for analysis")
        return df
    
    def normality_tests(self, data, variable_name="amount_gbp"):
        """
        Comprehensive normality testing
        Multiple tests for robustness
        """
        results = {}
        
        # Remove outliers for better normality assessment
        Q1 = data.quantile(0.25)
        Q3 = data.quantile(0.75)
        IQR = Q3 - Q1
        filtered = data[(data >= Q1 - 1.5*IQR) & (data <= Q3 + 1.5*IQR)]
        
        # Ensure we have enough data
        if len(filtered) < 3:
            logger.warning("Not enough data for normality tests after filtering")
            return {
                'error': 'Insufficient data after outlier removal',
                'consensus': {'is_normal': False, 'confidence': 0.0}
            }
        
        # Shapiro-Wilk test (best for n < 5000)
        sample = filtered.sample(min(5000, len(filtered))) if len(filtered) > 5000 else filtered
        stat, p_value = shapiro(sample)
        results['shapiro_wilk'] = {
            'statistic': float(stat),
            'p_value': float(p_value),
            'is_normal': p_value > 0.05
        }
        
        # Anderson-Darling test
        result = anderson(filtered)
        results['anderson_darling'] = {
            'statistic': float(result.statistic),
            'critical_values': result.critical_values.tolist(),
            'significance_levels': result.significance_level.tolist(),
            'is_normal': result.statistic < result.critical_values[2]  # 5% level
        }
        
        # Jarque-Bera test
        stat, p_value = jarque_bera(filtered)
        results['jarque_bera'] = {
            'statistic': float(stat),
            'p_value': float(p_value),
            'is_normal': p_value > 0.05
        }
        
        # D'Agostino-Pearson test
        stat, p_value = normaltest(filtered)
        results['dagostino_pearson'] = {
            'statistic': float(stat),
            'p_value': float(p_value),
            'is_normal': p_value > 0.05
        }
        
        # Consensus
        normal_count = sum([r['is_normal'] for r in results.values()])
        results['consensus'] = {
            'is_normal': normal_count >= 2,
            'confidence': normal_count / len(results)
        }
        
        return results
    
    def stationarity_tests(self, time_series):
        """Test for time series stationarity"""
        results = {}
        
        # Augmented Dickey-Fuller test
        adf_result = adfuller(time_series, autolag='AIC')
        results['adf'] = {
            'statistic': float(adf_result[0]),
            'p_value': float(adf_result[1]),
            'critical_values': adf_result[4],
            'is_stationary': adf_result[1] < 0.05
        }
        
        # KPSS test (opposite null hypothesis)
        kpss_result = kpss(time_series, regression='c', nlags='auto')
        results['kpss'] = {
            'statistic': float(kpss_result[0]),
            'p_value': float(kpss_result[1]),
            'critical_values': kpss_result[3],
            'is_stationary': kpss_result[1] > 0.05
        }
        
        # Ljung-Box test for autocorrelation
        lb_result = acorr_ljungbox(time_series, lags=10, return_df=True)
        results['ljung_box'] = {
            'statistics': lb_result['lb_stat'].tolist(),
            'p_values': lb_result['lb_pvalue'].tolist(),
            'has_autocorrelation': any(lb_result['lb_pvalue'] < 0.05)
        }
        
        return results
    
    def distribution_analysis(self, data):
        """Analyze distribution characteristics"""
        results = {
            'mean': float(data.mean()),
            'median': float(data.median()),
            'std': float(data.std()),
            'variance': float(data.var()),
            'skewness': float(data.skew()),
            'kurtosis': float(data.kurtosis()),
            'min': float(data.min()),
            'max': float(data.max()),
            'range': float(data.max() - data.min()),
            'iqr': float(data.quantile(0.75) - data.quantile(0.25)),
            'cv': float(data.std() / data.mean()) if data.mean() != 0 else np.inf,
            'percentiles': {
                '1%': float(data.quantile(0.01)),
                '5%': float(data.quantile(0.05)),
                '10%': float(data.quantile(0.10)),
                '25%': float(data.quantile(0.25)),
                '50%': float(data.quantile(0.50)),
                '75%': float(data.quantile(0.75)),
                '90%': float(data.quantile(0.90)),
                '95%': float(data.quantile(0.95)),
                '99%': float(data.quantile(0.99))
            }
        }
        
        # Moment analysis
        results['moments'] = {
            '1st': float(data.mean()),
            '2nd': float((data**2).mean()),
            '3rd': float((data**3).mean()),
            '4th': float((data**4).mean())
        }
        
        # Outlier detection
        Q1 = data.quantile(0.25)
        Q3 = data.quantile(0.75)
        IQR = Q3 - Q1
        outliers = data[(data < Q1 - 1.5*IQR) | (data > Q3 + 1.5*IQR)]
        results['outliers'] = {
            'count': len(outliers),
            'percentage': float(len(outliers) / len(data) * 100),
            'sum': float(outliers.sum()),
            'impact_on_mean': float((data.mean() - data[~data.index.isin(outliers.index)].mean()) if len(outliers) > 0 else 0)
        }
        
        return results
    
    def hypothesis_testing(self, df):
        """Perform various hypothesis tests"""
        results = {}
        
        # Test 1: Is mean GP different from zero?
        t_stat, p_value = stats.ttest_1samp(df['amount_gbp'], 0)
        results['mean_gp_test'] = {
            'null_hypothesis': 'Mean GP equals zero',
            'test_statistic': float(t_stat),
            'p_value': float(p_value),
            'reject_null': p_value < 0.05,
            'conclusion': 'GP is significantly different from zero' if p_value < 0.05 else 'Cannot reject that GP equals zero'
        }
        
        # Test 2: Are GP distributions different across user types?
        user_types = df['user_type'].unique()
        groups = [df[df['user_type'] == ut]['amount_gbp'] for ut in user_types]
        f_stat, p_value = f_oneway(*groups)
        results['user_type_anova'] = {
            'null_hypothesis': 'All user types have same mean GP',
            'test_statistic': float(f_stat),
            'p_value': float(p_value),
            'reject_null': p_value < 0.05,
            'conclusion': 'User types have different GP' if p_value < 0.05 else 'User types have similar GP'
        }
        
        # Test 3: Kruskal-Wallis (non-parametric alternative)
        h_stat, p_value = kruskal(*groups)
        results['kruskal_wallis'] = {
            'null_hypothesis': 'All user types have same GP distribution',
            'test_statistic': float(h_stat),
            'p_value': float(p_value),
            'reject_null': p_value < 0.05
        }
        
        # Test 4: Chi-square test for independence (user_type vs profitability)
        df['profitable'] = df['amount_gbp'] > 0
        contingency = pd.crosstab(df['user_type'], df['profitable'])
        chi2, p_value, dof, expected = chi2_contingency(contingency)
        results['chi_square_independence'] = {
            'null_hypothesis': 'User type and profitability are independent',
            'test_statistic': float(chi2),
            'p_value': float(p_value),
            'degrees_of_freedom': int(dof),
            'reject_null': p_value < 0.05
        }
        
        return results
    
    def correlation_analysis(self, df):
        """Analyze correlations between numerical variables"""
        # Create pivot for correlation analysis
        daily_metrics = df.groupby('pnl_date').agg({
            'amount_gbp': ['sum', 'mean', 'std', 'count'],
            'user_id': 'nunique'
        }).reset_index()
        
        daily_metrics.columns = ['date', 'total_gp', 'mean_gp', 'std_gp', 'transaction_count', 'unique_users']
        
        # Calculate correlations
        corr_matrix = daily_metrics[['total_gp', 'mean_gp', 'std_gp', 'transaction_count', 'unique_users']].corr()
        
        # Test significance of correlations
        n = len(daily_metrics)
        significance_matrix = {}
        
        for col1 in corr_matrix.columns:
            significance_matrix[col1] = {}
            for col2 in corr_matrix.columns:
                if col1 != col2:
                    r = corr_matrix.loc[col1, col2]
                    t_stat = r * np.sqrt(n - 2) / np.sqrt(1 - r**2)
                    p_value = 2 * (1 - stats.t.cdf(abs(t_stat), n - 2))
                    significance_matrix[col1][col2] = {
                        'correlation': float(r),
                        'p_value': float(p_value),
                        'is_significant': p_value < 0.05
                    }
        
        return {
            'correlation_matrix': corr_matrix.to_dict(),
            'significance_tests': significance_matrix
        }
    
    def run_analysis(self):
        """Execute complete statistical baseline analysis"""
        logger.info("🚀 Starting statistical baseline analysis...")
        
        # Load data
        df = self.load_data()
        
        # 1. Distribution Analysis
        logger.info("📊 Analyzing distributions...")
        self.results['distribution'] = self.distribution_analysis(df['amount_gbp'])
        
        # 2. Normality Tests
        logger.info("📈 Testing normality...")
        self.results['normality'] = self.normality_tests(df['amount_gbp'])
        
        # 3. Time Series Analysis
        logger.info("⏰ Analyzing time series properties...")
        daily_gp = df.groupby('pnl_date')['amount_gbp'].sum()
        self.results['stationarity'] = self.stationarity_tests(daily_gp)
        
        # 4. Hypothesis Testing
        logger.info("🔬 Performing hypothesis tests...")
        self.results['hypothesis_tests'] = self.hypothesis_testing(df)
        
        # 5. Correlation Analysis
        logger.info("🔗 Analyzing correlations...")
        self.results['correlations'] = self.correlation_analysis(df)
        
        # 6. Segment Analysis
        logger.info("🎯 Analyzing segments...")
        self.results['segments'] = self.analyze_segments(df)
        
        # Add metadata
        self.results['metadata'] = {
            'analysis_date': datetime.now().isoformat(),
            'record_count': len(df),
            'date_range': {
                'start': str(df['pnl_date'].min()),
                'end': str(df['pnl_date'].max()),
                'days': (df['pnl_date'].max() - df['pnl_date'].min()).days + 1
            }
        }
        
        # Calculate confidence scores
        self.results['confidence_scores'] = self.calculate_confidence()
        
        logger.info("✅ Statistical baseline analysis complete!")
        
        return self.results
    
    def analyze_segments(self, df):
        """Analyze key segments"""
        segments = {}
        
        # By user type
        segments['by_user_type'] = df.groupby('user_type')['amount_gbp'].agg([
            'count', 'mean', 'median', 'std', 'sum'
        ]).to_dict('index')
        
        # By account level 1
        segments['by_account_l1'] = df.groupby('account_level_1')['amount_gbp'].agg([
            'count', 'mean', 'median', 'std', 'sum'
        ]).to_dict('index')
        
        # By country (top 10)
        segments['by_country'] = df.groupby('user_country')['amount_gbp'].agg([
            'count', 'mean', 'sum'
        ]).nlargest(10, 'sum').to_dict('index')
        
        return segments
    
    def calculate_confidence(self):
        """Calculate confidence in statistical findings"""
        confidence = {
            'normality': 1.0 if self.results['normality']['consensus']['is_normal'] else 0.5,
            'stationarity': 1.0 if self.results['stationarity']['adf']['is_stationary'] else 0.7,
            'hypothesis_validity': sum([
                1 for test in self.results['hypothesis_tests'].values() 
                if test.get('p_value', 1) < 0.05
            ]) / len(self.results['hypothesis_tests']),
            'overall': 0.0  # Will calculate
        }
        
        confidence['overall'] = np.mean(list(confidence.values())[:-1])
        
        return confidence
    
    def save_results(self, output_path):
        """Save results to JSON file"""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(self.results, f, indent=2, default=str)
        
        logger.info(f"📝 Results saved to {output_path}")

def main():
    """Main execution"""
    db_config = {
        'host': 'localhost',
        'database': 'revolut_gp_analysis',
        'user': 'alexanderfedin',
        'password': ''
    }
    
    analyzer = StatisticalBaseline(db_config)
    
    if analyzer.connect():
        results = analyzer.run_analysis()
        
        # Save results
        analyzer.save_results(
            '/Users/alexanderfedin/Projects/demos/Khmel/reports-v2/intermediate_results/statistical_baseline.json'
        )
        
        # Save to database
        cur = analyzer.conn.cursor()
        for metric, value in results['distribution'].items():
            if not isinstance(value, dict):
                cur.execute("""
                    INSERT INTO analysis_v2.statistical_baseline 
                    (metric_name, mean_value, calculation_date)
                    VALUES (%s, %s, CURRENT_DATE)
                    ON CONFLICT DO NOTHING
                """, (f"gp_{metric}", value))
        
        analyzer.conn.commit()
        analyzer.conn.close()
        
        # Print summary
        print("\n📊 Statistical Baseline Summary")
        print("=" * 50)
        print(f"Mean GP: £{results['distribution']['mean']:.2f}")
        print(f"Median GP: £{results['distribution']['median']:.2f}")
        print(f"Std Dev: £{results['distribution']['std']:.2f}")
        print(f"Skewness: {results['distribution']['skewness']:.2f}")
        print(f"Outliers: {results['distribution']['outliers']['percentage']:.1f}%")
        print(f"Data is Normal: {results['normality']['consensus']['is_normal']}")
        print(f"Time Series is Stationary: {results['stationarity']['adf']['is_stationary']}")
        print(f"Overall Confidence: {results['confidence_scores']['overall']:.1%}")

if __name__ == '__main__':
    main()