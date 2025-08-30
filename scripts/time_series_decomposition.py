#!/usr/bin/env python3
"""
Time Series Decomposition Analysis for Revolut GP L90D Data
Advanced statistical modeling using Prophet, SARIMA, and STL decomposition
"""

import pandas as pd
import numpy as np
import psycopg2
import json
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Statistical and ML libraries
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import scipy.stats as stats
from scipy import signal
import statsmodels.api as sm
from statsmodels.tsa.seasonal import STL
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.stattools import adfuller, kpss

# Visualization
import matplotlib.pyplot as plt
import seaborn as sns
plt.style.use('seaborn-v0_8-darkgrid')

# Prophet for advanced time series forecasting
try:
    from prophet import Prophet
    PROPHET_AVAILABLE = True
except ImportError:
    PROPHET_AVAILABLE = False
    print("Prophet not available - using alternative methods")

class TimeSeriesAnalyzer:
    """Advanced Time Series Analysis for Revolut GP Data"""
    
    def __init__(self):
        self.conn = None
        self.results = {}
        self.connect_db()
    
    def connect_db(self):
        """Connect to PostgreSQL database"""
        try:
            self.conn = psycopg2.connect(
                host="localhost",
                database="revolut_gp_analysis", 
                user="alexanderfedin"
            )
            print("✅ Database connection established")
        except Exception as e:
            print(f"❌ Database connection failed: {e}")
            raise
    
    def load_daily_timeseries(self):
        """Load and prepare daily time series data"""
        query = """
        SELECT 
            pnl_date,
            COUNT(DISTINCT user_id) as daily_users,
            SUM(amount_gbp) as daily_gp_gbp,
            AVG(amount_gbp) as avg_gp_per_user,
            COUNT(*) as daily_transactions,
            SUM(CASE WHEN amount_gbp > 0 THEN amount_gbp ELSE 0 END) as positive_gp,
            SUM(CASE WHEN amount_gbp < 0 THEN amount_gbp ELSE 0 END) as negative_gp,
            -- Plan type distribution
            SUM(CASE WHEN user_plan = 'STANDARD' THEN amount_gbp ELSE 0 END) as standard_gp,
            SUM(CASE WHEN user_plan = 'PLUS' THEN amount_gbp ELSE 0 END) as plus_gp,
            SUM(CASE WHEN user_plan = 'PREMIUM' THEN amount_gbp ELSE 0 END) as premium_gp,
            SUM(CASE WHEN user_plan = 'METAL' THEN amount_gbp ELSE 0 END) as metal_gp,
            SUM(CASE WHEN user_plan = 'ULTRA' THEN amount_gbp ELSE 0 END) as ultra_gp,
            -- Product line breakdown
            SUM(CASE WHEN account_level_1 ILIKE '%card%' OR account_level_2 ILIKE '%payment%' THEN amount_gbp ELSE 0 END) as cards_gp,
            SUM(CASE WHEN account_level_1 ILIKE '%fx%' OR account_level_2 ILIKE '%exchange%' THEN amount_gbp ELSE 0 END) as fx_gp,
            SUM(CASE WHEN account_level_2 ILIKE '%transfer%' THEN amount_gbp ELSE 0 END) as transfer_gp,
            SUM(CASE WHEN account_level_2 ILIKE '%subscription%' THEN amount_gbp ELSE 0 END) as subscription_gp,
            SUM(CASE WHEN account_level_1 ILIKE '%business%' THEN amount_gbp ELSE 0 END) as business_gp
        FROM public.transactions 
        WHERE pnl_date IS NOT NULL
        GROUP BY pnl_date 
        ORDER BY pnl_date
        """
        
        df = pd.read_sql(query, self.conn)
        df['pnl_date'] = pd.to_datetime(df['pnl_date'])
        df = df.set_index('pnl_date')
        
        # Fill any missing dates
        date_range = pd.date_range(start=df.index.min(), end=df.index.max(), freq='D')
        df = df.reindex(date_range, fill_value=0)
        
        print(f"✅ Loaded {len(df)} days of time series data")
        print(f"📅 Date range: {df.index.min().date()} to {df.index.max().date()}")
        
        return df
    
    def stationarity_tests(self, series, name):
        """Perform comprehensive stationarity tests"""
        results = {}
        
        # Augmented Dickey-Fuller test
        adf_stat, adf_pvalue, adf_used_lag, adf_nobs, adf_critical_values, adf_icbest = adfuller(series.dropna())
        results['adf'] = {
            'statistic': adf_stat,
            'p_value': adf_pvalue,
            'critical_values': adf_critical_values,
            'is_stationary': adf_pvalue < 0.05
        }
        
        # KPSS test
        kpss_stat, kpss_pvalue, kpss_lags, kpss_critical_values = kpss(series.dropna())
        results['kpss'] = {
            'statistic': kpss_stat,
            'p_value': kpss_pvalue,
            'critical_values': kpss_critical_values,
            'is_stationary': kpss_pvalue > 0.05
        }
        
        # Overall assessment
        results['assessment'] = {
            'series_name': name,
            'likely_stationary': results['adf']['is_stationary'] and results['kpss']['is_stationary'],
            'adf_verdict': 'Stationary' if results['adf']['is_stationary'] else 'Non-stationary',
            'kpss_verdict': 'Stationary' if results['kpss']['is_stationary'] else 'Non-stationary'
        }
        
        return results
    
    def stl_decomposition(self, series, name, period=7):
        """STL (Seasonal and Trend decomposition using Loess)"""
        try:
            # Ensure we have enough data points
            if len(series.dropna()) < period * 2:
                return None
                
            stl = STL(series.dropna(), seasonal=period, robust=True)
            decomposition = stl.fit()
            
            result = {
                'series_name': name,
                'trend': decomposition.trend.tolist(),
                'seasonal': decomposition.seasonal.tolist(), 
                'residual': decomposition.resid.tolist(),
                'trend_strength': 1 - (decomposition.resid.var() / (decomposition.trend + decomposition.resid).var()),
                'seasonal_strength': 1 - (decomposition.resid.var() / (decomposition.seasonal + decomposition.resid).var())
            }
            
            # Save plot
            fig, axes = plt.subplots(4, 1, figsize=(12, 8))
            decomposition.observed.plot(ax=axes[0], title=f'{name} - Original')
            decomposition.trend.plot(ax=axes[1], title='Trend')
            decomposition.seasonal.plot(ax=axes[2], title='Seasonal')
            decomposition.resid.plot(ax=axes[3], title='Residual')
            plt.tight_layout()
            plt.savefig(f'/Users/alexanderfedin/Projects/demos/Khmel/reports-v2/05_time_series/stl_decomposition_{name.lower().replace(" ", "_")}.png', dpi=300)
            plt.close()
            
            return result
            
        except Exception as e:
            print(f"❌ STL decomposition failed for {name}: {e}")
            return None
    
    def arima_analysis(self, series, name, max_p=3, max_d=2, max_q=3):
        """ARIMA model fitting and forecasting"""
        try:
            # Clean series
            clean_series = series.dropna()
            if len(clean_series) < 20:
                return None
            
            # Find best ARIMA parameters using AIC
            best_aic = np.inf
            best_order = None
            best_model = None
            
            for p in range(max_p + 1):
                for d in range(max_d + 1):
                    for q in range(max_q + 1):
                        try:
                            model = ARIMA(clean_series, order=(p, d, q))
                            fitted_model = model.fit()
                            if fitted_model.aic < best_aic:
                                best_aic = fitted_model.aic
                                best_order = (p, d, q)
                                best_model = fitted_model
                        except:
                            continue
            
            if best_model is None:
                return None
            
            # Generate forecast
            forecast_steps = 14  # 2 weeks
            forecast = best_model.forecast(steps=forecast_steps)
            forecast_ci = best_model.get_forecast(steps=forecast_steps).conf_int()
            
            result = {
                'series_name': name,
                'best_order': best_order,
                'aic': best_aic,
                'forecast_values': forecast.tolist(),
                'forecast_lower': forecast_ci.iloc[:, 0].tolist(),
                'forecast_upper': forecast_ci.iloc[:, 1].tolist(),
                'model_summary': {
                    'coefficients': best_model.params.to_dict(),
                    'pvalues': best_model.pvalues.to_dict(),
                    'residual_autocorr': sm.stats.diagnostic.acorr_ljungbox(best_model.resid, lags=10, return_df=True)['lb_pvalue'].iloc[-1]
                }
            }
            
            return result
            
        except Exception as e:
            print(f"❌ ARIMA analysis failed for {name}: {e}")
            return None
    
    def prophet_analysis(self, series, name):
        """Prophet time series forecasting"""
        if not PROPHET_AVAILABLE:
            return None
            
        try:
            # Prepare data for Prophet
            df_prophet = pd.DataFrame({
                'ds': series.index,
                'y': series.values
            }).dropna()
            
            if len(df_prophet) < 20:
                return None
            
            # Initialize Prophet model
            model = Prophet(
                daily_seasonality=True,
                weekly_seasonality=True,
                yearly_seasonality=False,  # Not enough data
                changepoint_prior_scale=0.1,
                seasonality_prior_scale=10.0,
                interval_width=0.95
            )
            
            # Fit model
            model.fit(df_prophet)
            
            # Create future dataframe for forecasting
            future = model.make_future_dataframe(periods=14)  # 2 weeks
            forecast = model.predict(future)
            
            # Extract results
            result = {
                'series_name': name,
                'forecast_dates': forecast['ds'].dt.strftime('%Y-%m-%d').tolist(),
                'forecast_values': forecast['yhat'].tolist(),
                'forecast_lower': forecast['yhat_lower'].tolist(),
                'forecast_upper': forecast['yhat_upper'].tolist(),
                'trend': forecast['trend'].tolist(),
                'weekly_seasonality': forecast['weekly'].tolist() if 'weekly' in forecast.columns else None,
                'changepoints': model.changepoints.strftime('%Y-%m-%d').tolist(),
                'changepoint_magnitudes': model.params['delta'].tolist() if 'delta' in model.params else None
            }
            
            # Save forecast plot
            fig = model.plot(forecast)
            plt.title(f'{name} - Prophet Forecast')
            plt.savefig(f'/Users/alexanderfedin/Projects/demos/Khmel/reports-v2/05_time_series/prophet_forecast_{name.lower().replace(" ", "_")}.png', dpi=300)
            plt.close()
            
            return result
            
        except Exception as e:
            print(f"❌ Prophet analysis failed for {name}: {e}")
            return None
    
    def cyclical_patterns(self, df):
        """Detect cyclical patterns in the data"""
        results = {}
        
        # Day of week analysis
        df_dow = df.copy()
        df_dow['day_of_week'] = df_dow.index.dayofweek
        df_dow['day_name'] = df_dow.index.strftime('%A')
        
        dow_stats = df_dow.groupby('day_of_week').agg({
            'daily_gp_gbp': ['mean', 'std', 'count'],
            'daily_users': ['mean', 'std'],
            'daily_transactions': ['mean', 'std']
        }).round(4)
        
        results['day_of_week_patterns'] = {
            'gp_by_dow': df_dow.groupby('day_name')['daily_gp_gbp'].mean().to_dict(),
            'users_by_dow': df_dow.groupby('day_name')['daily_users'].mean().to_dict(),
            'transactions_by_dow': df_dow.groupby('day_name')['daily_transactions'].mean().to_dict()
        }
        
        # Weekly patterns using FFT
        gp_series = df['daily_gp_gbp'].fillna(0)
        fft = np.fft.fft(gp_series)
        freqs = np.fft.fftfreq(len(gp_series))
        
        # Find dominant frequencies
        magnitude = np.abs(fft)
        dominant_freq_idx = np.argsort(magnitude)[-5:]  # Top 5 frequencies
        dominant_frequencies = freqs[dominant_freq_idx]
        dominant_periods = [1/abs(f) if f != 0 else np.inf for f in dominant_frequencies]
        
        results['spectral_analysis'] = {
            'dominant_periods': [p for p in dominant_periods if 1 < p < len(gp_series)/2],
            'weekly_cycle_strength': magnitude[np.argmin(np.abs(freqs - 1/7))] / magnitude[0] if len(freqs) > 7 else 0
        }
        
        return results
    
    def regime_change_detection(self, series, name):
        """Detect structural breaks and regime changes"""
        try:
            clean_series = series.dropna()
            if len(clean_series) < 20:
                return None
            
            # Calculate rolling statistics
            window = min(7, len(clean_series) // 4)
            rolling_mean = clean_series.rolling(window=window).mean()
            rolling_std = clean_series.rolling(window=window).std()
            
            # Detect regime changes using CUSUM
            cusum_pos = []
            cusum_neg = []
            threshold = 2 * clean_series.std()
            
            for i, value in enumerate(clean_series):
                if i == 0:
                    cusum_pos.append(max(0, value - clean_series.mean() - threshold))
                    cusum_neg.append(max(0, clean_series.mean() - value - threshold))
                else:
                    cusum_pos.append(max(0, cusum_pos[-1] + value - clean_series.mean() - threshold))
                    cusum_neg.append(max(0, cusum_neg[-1] + clean_series.mean() - value - threshold))
            
            # Find changepoints
            changepoints = []
            for i, (pos, neg) in enumerate(zip(cusum_pos, cusum_neg)):
                if pos > 3 * threshold or neg > 3 * threshold:
                    changepoints.append(clean_series.index[i])
            
            result = {
                'series_name': name,
                'changepoints': [cp.strftime('%Y-%m-%d') for cp in changepoints],
                'cusum_threshold': threshold,
                'regime_statistics': {
                    'mean_before_first_change': clean_series[:changepoints[0]].mean() if changepoints else clean_series.mean(),
                    'mean_after_first_change': clean_series[changepoints[0]:].mean() if changepoints else clean_series.mean(),
                    'volatility_change': clean_series[changepoints[0]:].std() / clean_series[:changepoints[0]].std() if changepoints and len(clean_series[:changepoints[0]]) > 1 else 1.0
                }
            }
            
            return result
            
        except Exception as e:
            print(f"❌ Regime change detection failed for {name}: {e}")
            return None
    
    def run_comprehensive_analysis(self):
        """Run complete time series analysis suite"""
        print("🚀 Starting comprehensive time series decomposition analysis...")
        
        # Load data
        df = self.load_daily_timeseries()
        
        # Key metrics to analyze
        metrics = {
            'Daily GP': 'daily_gp_gbp',
            'Daily Users': 'daily_users',
            'Average GP per User': 'avg_gp_per_user',
            'Daily Transactions': 'daily_transactions',
            'Cards GP': 'cards_gp',
            'FX GP': 'fx_gp',
            'Transfer GP': 'transfer_gp',
            'Subscription GP': 'subscription_gp',
            'Business GP': 'business_gp'
        }
        
        analysis_results = {
            'analysis_metadata': {
                'analysis_date': datetime.now().isoformat(),
                'data_period': {
                    'start': df.index.min().strftime('%Y-%m-%d'),
                    'end': df.index.max().strftime('%Y-%m-%d'),
                    'days': len(df)
                },
                'methods_used': ['STL_decomposition', 'ARIMA', 'Prophet', 'Stationarity_tests', 'Regime_detection', 'Cyclical_patterns']
            },
            'stationarity_tests': {},
            'stl_decomposition': {},
            'arima_models': {},
            'prophet_forecasts': {},
            'regime_changes': {},
            'cyclical_patterns': {},
            'summary_insights': {}
        }
        
        # Create output directory
        import os
        os.makedirs('/Users/alexanderfedin/Projects/demos/Khmel/reports-v2/05_time_series', exist_ok=True)
        
        # Analyze each metric
        for name, column in metrics.items():
            print(f"📊 Analyzing {name}...")
            
            series = df[column]
            
            # Stationarity tests
            stationarity = self.stationarity_tests(series, name)
            analysis_results['stationarity_tests'][name] = stationarity
            
            # STL decomposition
            stl_result = self.stl_decomposition(series, name)
            if stl_result:
                analysis_results['stl_decomposition'][name] = stl_result
            
            # ARIMA modeling
            arima_result = self.arima_analysis(series, name)
            if arima_result:
                analysis_results['arima_models'][name] = arima_result
            
            # Prophet forecasting
            prophet_result = self.prophet_analysis(series, name)
            if prophet_result:
                analysis_results['prophet_forecasts'][name] = prophet_result
            
            # Regime change detection
            regime_result = self.regime_change_detection(series, name)
            if regime_result:
                analysis_results['regime_changes'][name] = regime_result
        
        # Cyclical patterns analysis
        analysis_results['cyclical_patterns'] = self.cyclical_patterns(df)
        
        # Generate summary insights
        analysis_results['summary_insights'] = self.generate_insights(analysis_results, df)
        
        # Save results
        output_file = '/Users/alexanderfedin/Projects/demos/Khmel/reports-v2/05_time_series/comprehensive_time_series_analysis.json'
        with open(output_file, 'w') as f:
            json.dump(analysis_results, f, indent=2, default=str)
        
        print(f"✅ Complete time series analysis saved to: {output_file}")
        return analysis_results
    
    def generate_insights(self, results, df):
        """Generate executive insights from analysis results"""
        insights = {
            'key_findings': [],
            'trend_analysis': {},
            'seasonality_insights': {},
            'forecasting_recommendations': {},
            'risk_assessment': {}
        }
        
        # Analyze GP trends
        daily_gp = df['daily_gp_gbp']
        gp_trend = np.polyfit(range(len(daily_gp)), daily_gp, 1)[0]
        
        insights['trend_analysis'] = {
            'daily_gp_trend_slope': gp_trend,
            'trend_direction': 'Increasing' if gp_trend > 0 else 'Decreasing',
            'trend_significance': 'High' if abs(gp_trend) > daily_gp.std() / 10 else 'Low',
            'volatility_level': daily_gp.std() / daily_gp.mean() if daily_gp.mean() != 0 else 0
        }
        
        # Key findings
        if gp_trend > 0:
            insights['key_findings'].append(f"Daily GP shows positive trend of £{gp_trend:.2f} per day")
        else:
            insights['key_findings'].append(f"Daily GP shows negative trend of £{abs(gp_trend):.2f} per day decline")
        
        # Seasonality insights from cyclical patterns
        if 'cyclical_patterns' in results:
            dow_patterns = results['cyclical_patterns']['day_of_week_patterns']['gp_by_dow']
            best_day = max(dow_patterns.keys(), key=lambda k: dow_patterns[k])
            worst_day = min(dow_patterns.keys(), key=lambda k: dow_patterns[k])
            
            insights['seasonality_insights'] = {
                'best_day_of_week': best_day,
                'worst_day_of_week': worst_day,
                'weekly_volatility': (max(dow_patterns.values()) - min(dow_patterns.values())) / np.mean(list(dow_patterns.values()))
            }
            
            insights['key_findings'].append(f"{best_day} is the best performing day, {worst_day} is the worst")
        
        # Risk assessment
        insights['risk_assessment'] = {
            'high_volatility_periods': len([x for x in df['daily_gp_gbp'] if abs(x - df['daily_gp_gbp'].mean()) > 2 * df['daily_gp_gbp'].std()]),
            'negative_gp_days': len(df[df['daily_gp_gbp'] < 0]),
            'revenue_concentration_risk': df['cards_gp'].sum() / df['daily_gp_gbp'].sum() if df['daily_gp_gbp'].sum() != 0 else 0
        }
        
        return insights

if __name__ == "__main__":
    analyzer = TimeSeriesAnalyzer()
    results = analyzer.run_comprehensive_analysis()
    print("\n🎉 Time series decomposition analysis complete!")