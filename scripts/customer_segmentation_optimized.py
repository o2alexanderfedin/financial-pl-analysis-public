#!/usr/bin/env python3
"""
Optimized Customer Segmentation Analysis for Revolut GP Data
===========================================================

High-performance version with strategic sampling for comprehensive insights.

Author: AI Analysis System
Date: 2025-08-30
"""

import pandas as pd
import numpy as np
import psycopg2
import json
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
from scipy import stats
from datetime import datetime, timedelta
import warnings
import os
from pathlib import Path

warnings.filterwarnings('ignore')
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class OptimizedCustomerSegmentation:
    """
    Optimized customer segmentation analysis with strategic sampling
    """
    
    def __init__(self, db_config, sample_size=50000):
        self.db_config = db_config
        self.sample_size = sample_size
        self.data = None
        self.customer_features = None
        self.segments = {}
        self.results = {}
        
    def connect_to_database(self):
        """Connect to PostgreSQL database"""
        try:
            conn = psycopg2.connect(**self.db_config)
            print("✓ Successfully connected to database")
            return conn
        except Exception as e:
            print(f"✗ Database connection failed: {e}")
            return None
    
    def load_and_sample_data(self):
        """Load data with strategic sampling for performance"""
        print(f"\n=== DATA LOADING (STRATEGIC SAMPLING) ===")
        
        conn = self.connect_to_database()
        if not conn:
            return False
        
        # First, get total count and date range
        count_query = """
        SELECT 
            COUNT(*) as total_count,
            MIN(pnl_date) as min_date,
            MAX(pnl_date) as max_date,
            COUNT(DISTINCT user_id) as unique_customers
        FROM public.transactions
        WHERE pnl_date IS NOT NULL AND amount_gbp IS NOT NULL AND user_id IS NOT NULL;
        """
        
        stats_df = pd.read_sql(count_query, conn)
        print(f"✓ Total transactions available: {stats_df.iloc[0]['total_count']:,}")
        print(f"✓ Unique customers: {stats_df.iloc[0]['unique_customers']:,}")
        print(f"✓ Date range: {stats_df.iloc[0]['min_date']} to {stats_df.iloc[0]['max_date']}")
        
        # Strategic sampling: Get a representative sample
        sample_query = f"""
        SELECT 
            user_id as customer_id,
            pnl_date as transaction_date,
            amount_gbp as amount,
            amount_gbp as gp_amount,
            account_level_1 as product_type,
            user_plan as plan_type,
            user_country as country,
            'GBP' as currency,
            account_level_2 as transaction_type
        FROM public.transactions
        WHERE pnl_date IS NOT NULL
            AND amount_gbp IS NOT NULL
            AND user_id IS NOT NULL
            AND amount_gbp != 0
        ORDER BY RANDOM()
        LIMIT {self.sample_size};
        """
        
        try:
            self.data = pd.read_sql(sample_query, conn)
            conn.close()
            
            print(f"✓ Loaded sample: {len(self.data):,} transactions")
            print(f"✓ Sample customers: {self.data['customer_id'].nunique():,}")
            print(f"✓ Sample coverage: {len(self.data)/stats_df.iloc[0]['total_count']*100:.2f}% of transactions")
            
            # Data quality checks
            self.perform_data_quality_checks()
            return True
            
        except Exception as e:
            print(f"✗ Data loading failed: {e}")
            conn.close()
            return False
    
    def perform_data_quality_checks(self):
        """Perform comprehensive data quality checks"""
        print("\n--- Data Quality Assessment ---")
        
        missing_data = self.data.isnull().sum()
        if missing_data.sum() > 0:
            print("Missing values detected:")
            for col, count in missing_data[missing_data > 0].items():
                print(f"  {col}: {count:,} ({count/len(self.data)*100:.2f}%)")
        else:
            print("✓ No missing values detected")
        
        print(f"\nKey statistics:")
        print(f"  GP Amount: ${self.data['gp_amount'].sum():,.2f} total")
        print(f"  Avg GP per transaction: ${self.data['gp_amount'].mean():.4f}")
        print(f"  GP Range: ${self.data['gp_amount'].min():.4f} to ${self.data['gp_amount'].max():.2f}")
        print(f"  Countries: {self.data['country'].nunique()}")
        print(f"  Product types: {self.data['product_type'].nunique()}")
        print(f"  Plan types: {self.data['plan_type'].nunique()}")
    
    def create_customer_features(self):
        """Create customer-level features for segmentation"""
        print("\n=== CUSTOMER FEATURE ENGINEERING ===")
        
        self.data['transaction_date'] = pd.to_datetime(self.data['transaction_date'])
        reference_date = self.data['transaction_date'].max()
        print(f"Reference date: {reference_date}")
        
        # Create customer-level aggregations
        customer_agg = self.data.groupby('customer_id').agg({
            'transaction_date': ['count', 'max', 'min'],
            'amount': ['sum', 'mean', 'std', 'max'],
            'gp_amount': ['sum', 'mean', 'max'],
            'product_type': 'nunique',
            'country': lambda x: x.mode().iloc[0] if not x.mode().empty else x.iloc[0],
            'plan_type': lambda x: x.mode().iloc[0] if not x.mode().empty else x.iloc[0]
        }).round(4)
        
        # Flatten column names
        customer_agg.columns = ['_'.join(col).strip() for col in customer_agg.columns]
        customer_agg = customer_agg.rename(columns={
            'transaction_date_count': 'frequency',
            'transaction_date_max': 'last_transaction_date',
            'transaction_date_min': 'first_transaction_date',
            'amount_sum': 'total_amount',
            'amount_mean': 'avg_transaction_amount',
            'amount_std': 'amount_volatility',
            'amount_max': 'max_transaction_amount',
            'gp_amount_sum': 'total_gp',
            'gp_amount_mean': 'avg_gp_per_transaction',
            'gp_amount_max': 'max_gp_transaction',
            'product_type_nunique': 'product_diversity',
            'country_<lambda>': 'primary_country',
            'plan_type_<lambda>': 'primary_plan_type'
        })
        
        # Calculate derived features
        customer_agg['recency'] = (reference_date - customer_agg['last_transaction_date']).dt.days
        customer_agg['customer_lifetime_days'] = (customer_agg['last_transaction_date'] - customer_agg['first_transaction_date']).dt.days + 1
        customer_agg['transaction_velocity'] = customer_agg['frequency'] / customer_agg['customer_lifetime_days']
        
        # Fill NaN values
        customer_agg['amount_volatility'] = customer_agg['amount_volatility'].fillna(0)
        customer_agg['transaction_velocity'] = customer_agg['transaction_velocity'].fillna(1.0)
        
        self.customer_features = customer_agg.reset_index()
        print(f"✓ Created features for {len(self.customer_features):,} customers")
        
        return self.customer_features
    
    def perform_rfm_analysis(self):
        """Perform RFM analysis with robust scoring"""
        print("\n=== RFM ANALYSIS ===")
        
        rfm_data = self.customer_features.copy()
        
        # Robust percentile-based scoring
        def create_robust_score(series, ascending=True, bins=5):
            percentiles = np.linspace(0, 1, bins + 1)[1:-1]  # Exclude 0 and 1
            score = np.ones(len(series))
            
            if ascending:
                for i, p in enumerate(percentiles, 1):
                    score += (series >= series.quantile(p)).astype(int)
            else:
                for i, p in enumerate(reversed(percentiles), 1):
                    score += (series <= series.quantile(p)).astype(int)
            
            return score.astype(int)
        
        rfm_data['R_score'] = create_robust_score(rfm_data['recency'], ascending=False)
        rfm_data['F_score'] = create_robust_score(rfm_data['frequency'], ascending=True)
        rfm_data['M_score'] = create_robust_score(rfm_data['total_gp'], ascending=True)
        
        # Calculate combined RFM score
        rfm_data['RFM_total'] = rfm_data['R_score'] + rfm_data['F_score'] + rfm_data['M_score']
        
        # Define segments based on RFM scores
        def assign_rfm_segment(row):
            total_score = row['RFM_total']
            r_score = row['R_score']
            
            if total_score >= 12:
                return 'Champions'
            elif total_score >= 10:
                return 'Loyal Customers' if r_score >= 3 else 'At Risk'
            elif total_score >= 7:
                return 'Potential Loyalists' if r_score >= 3 else 'Cannot Lose Them'
            else:
                return 'New Customers' if r_score >= 3 else 'Lost Customers'
        
        rfm_data['RFM_segment'] = rfm_data.apply(assign_rfm_segment, axis=1)
        
        # Calculate segment statistics
        segment_stats = rfm_data.groupby('RFM_segment').agg({
            'customer_id': 'count',
            'total_gp': ['sum', 'mean'],
            'frequency': 'mean',
            'recency': 'mean'
        }).round(2)
        
        segment_stats.columns = ['customer_count', 'total_gp_sum', 'avg_gp_per_customer', 'avg_frequency', 'avg_recency']
        segment_stats['gp_percentage'] = (segment_stats['total_gp_sum'] / segment_stats['total_gp_sum'].sum() * 100).round(2)
        segment_stats['customer_percentage'] = (segment_stats['customer_count'] / segment_stats['customer_count'].sum() * 100).round(2)
        
        self.segments['RFM'] = {
            'data': rfm_data,
            'stats': segment_stats,
            'method': 'RFM Analysis'
        }
        
        print("✓ RFM Analysis completed")
        for segment, stats in segment_stats.iterrows():
            print(f"  {segment}: {stats['customer_count']:,} customers ({stats['customer_percentage']:.1f}%), ${stats['total_gp_sum']:,.2f} GP")
        
        return rfm_data
    
    def perform_kmeans_clustering(self):
        """Optimized K-means clustering"""
        print("\n=== K-MEANS CLUSTERING ===")
        
        clustering_features = ['frequency', 'recency', 'total_gp', 'avg_transaction_amount', 'transaction_velocity', 'product_diversity']
        cluster_data = self.customer_features[clustering_features].fillna(0)
        
        scaler = StandardScaler()
        scaled_data = scaler.fit_transform(cluster_data)
        
        # Quick optimal k selection (limited range for performance)
        silhouette_scores = []
        K_range = range(3, 8)  # Reduced range for performance
        
        for k in K_range:
            kmeans = KMeans(n_clusters=k, random_state=42, n_init=5)  # Reduced n_init
            cluster_labels = kmeans.fit_predict(scaled_data)
            silhouette_avg = silhouette_score(scaled_data, cluster_labels)
            silhouette_scores.append(silhouette_avg)
        
        optimal_k = K_range[np.argmax(silhouette_scores)]
        best_silhouette = max(silhouette_scores)
        
        print(f"✓ Optimal clusters: {optimal_k} (Silhouette: {best_silhouette:.3f})")
        
        # Final clustering
        final_kmeans = KMeans(n_clusters=optimal_k, random_state=42, n_init=10)
        cluster_labels = final_kmeans.fit_predict(scaled_data)
        
        cluster_results = self.customer_features.copy()
        cluster_results['kmeans_cluster'] = cluster_labels
        
        # Name clusters
        cluster_profiles = cluster_results.groupby('kmeans_cluster')[clustering_features].mean()
        cluster_names = {}
        
        for cluster_id in range(optimal_k):
            profile = cluster_profiles.loc[cluster_id]
            
            if profile['total_gp'] > cluster_profiles['total_gp'].quantile(0.7):
                name = 'High-Value'
            elif profile['recency'] < cluster_profiles['recency'].quantile(0.3):
                name = 'Recently Active'
            elif profile['frequency'] > cluster_profiles['frequency'].median():
                name = 'Frequent Users'
            else:
                name = 'Standard Users'
            
            cluster_names[cluster_id] = f"{name} (C{cluster_id})"
        
        cluster_results['cluster_name'] = cluster_results['kmeans_cluster'].map(cluster_names)
        
        # Statistics
        cluster_stats = cluster_results.groupby('cluster_name').agg({
            'customer_id': 'count',
            'total_gp': ['sum', 'mean'],
            'frequency': 'mean',
            'recency': 'mean'
        }).round(2)
        
        cluster_stats.columns = ['customer_count', 'total_gp_sum', 'avg_gp_per_customer', 'avg_frequency', 'avg_recency']
        cluster_stats['customer_percentage'] = (cluster_stats['customer_count'] / cluster_stats['customer_count'].sum() * 100).round(1)
        
        self.segments['K-Means'] = {
            'data': cluster_results,
            'stats': cluster_stats,
            'optimal_k': optimal_k,
            'silhouette_score': best_silhouette,
            'method': 'K-Means Clustering'
        }
        
        print("✓ K-means completed")
        for cluster, stats in cluster_stats.iterrows():
            print(f"  {cluster}: {stats['customer_count']:,} customers ({stats['customer_percentage']:.1f}%)")
        
        return cluster_results
    
    def calculate_clv_segments(self):
        """Calculate Customer Lifetime Value segments"""
        print("\n=== CLV ANALYSIS ===")
        
        clv_data = self.customer_features.copy()
        
        # Simplified CLV calculation
        clv_data['avg_purchase_value'] = clv_data['total_gp'] / clv_data['frequency']
        clv_data['annual_frequency'] = (clv_data['frequency'] / clv_data['customer_lifetime_days']) * 365
        clv_data['annual_frequency'] = clv_data['annual_frequency'].fillna(clv_data['frequency'] * 4)
        
        # Simple lifespan estimation
        def estimate_lifespan(recency):
            if recency <= 7:
                return 2.5
            elif recency <= 30:
                return 2.0
            elif recency <= 60:
                return 1.0
            else:
                return 0.5
        
        clv_data['estimated_lifespan'] = clv_data['recency'].apply(estimate_lifespan)
        clv_data['clv'] = clv_data['avg_purchase_value'] * clv_data['annual_frequency'] * clv_data['estimated_lifespan']
        clv_data['clv'] = clv_data['clv'].fillna(0)
        
        # CLV segments using percentiles
        percentiles = [0.2, 0.4, 0.6, 0.8]
        clv_cuts = clv_data['clv'].quantile(percentiles).tolist()
        
        def assign_clv_segment(clv):
            if clv <= clv_cuts[0]:
                return 'Low Value'
            elif clv <= clv_cuts[1]:
                return 'Below Average'
            elif clv <= clv_cuts[2]:
                return 'Average'
            elif clv <= clv_cuts[3]:
                return 'Above Average'
            else:
                return 'High Value'
        
        clv_data['clv_segment'] = clv_data['clv'].apply(assign_clv_segment)
        
        # Statistics
        clv_stats = clv_data.groupby('clv_segment').agg({
            'customer_id': 'count',
            'clv': ['sum', 'mean'],
            'total_gp': 'mean'
        }).round(2)
        
        clv_stats.columns = ['customer_count', 'total_clv', 'avg_clv', 'avg_current_gp']
        clv_stats['customer_percentage'] = (clv_stats['customer_count'] / clv_stats['customer_count'].sum() * 100).round(1)
        
        self.segments['CLV'] = {
            'data': clv_data,
            'stats': clv_stats,
            'method': 'Customer Lifetime Value'
        }
        
        print("✓ CLV Analysis completed")
        for segment, stats in clv_stats.iterrows():
            print(f"  {segment}: {stats['customer_count']:,} customers, avg CLV: ${stats['avg_clv']:,.2f}")
        
        return clv_data
    
    def analyze_geographic_segments(self):
        """Geographic segmentation"""
        print("\n=== GEOGRAPHIC ANALYSIS ===")
        
        geo_stats = self.customer_features.groupby('primary_country').agg({
            'customer_id': 'count',
            'total_gp': ['sum', 'mean'],
            'frequency': 'mean'
        }).round(2)
        
        geo_stats.columns = ['customer_count', 'total_gp_sum', 'avg_gp_per_customer', 'avg_frequency']
        geo_stats['customer_percentage'] = (geo_stats['customer_count'] / geo_stats['customer_count'].sum() * 100).round(1)
        geo_stats = geo_stats.sort_values('total_gp_sum', ascending=False)
        
        self.segments['Geographic'] = {
            'stats': geo_stats,
            'method': 'Geographic Segmentation'
        }
        
        print(f"✓ Analyzed {len(geo_stats)} countries")
        print("Top 5 markets:")
        for country, stats in geo_stats.head().iterrows():
            print(f"  {country}: {stats['customer_count']:,} customers, ${stats['total_gp_sum']:,.2f} GP")
        
        return geo_stats
    
    def identify_churn_risk(self):
        """Identify churn risk segments"""
        print("\n=== CHURN RISK ANALYSIS ===")
        
        churn_data = self.customer_features.copy()
        
        # Simplified churn risk scoring
        def calculate_risk_score(row):
            score = 0
            
            # Recency risk
            if row['recency'] > 60:
                score += 3
            elif row['recency'] > 30:
                score += 2
            elif row['recency'] > 14:
                score += 1
            
            # Frequency risk
            if row['frequency'] < churn_data['frequency'].quantile(0.25):
                score += 2
            
            # GP risk
            if row['total_gp'] < churn_data['total_gp'].quantile(0.25):
                score += 1
            
            return score
        
        churn_data['churn_risk_score'] = churn_data.apply(calculate_risk_score, axis=1)
        
        def categorize_risk(score):
            if score >= 5:
                return 'High Risk'
            elif score >= 3:
                return 'Medium Risk'
            elif score >= 1:
                return 'Low Risk'
            else:
                return 'Safe'
        
        churn_data['churn_risk_category'] = churn_data['churn_risk_score'].apply(categorize_risk)
        
        # Statistics
        churn_stats = churn_data.groupby('churn_risk_category').agg({
            'customer_id': 'count',
            'total_gp': ['sum', 'mean'],
            'churn_risk_score': 'mean'
        }).round(2)
        
        churn_stats.columns = ['customer_count', 'gp_at_risk', 'avg_gp_per_customer', 'avg_risk_score']
        churn_stats['customer_percentage'] = (churn_stats['customer_count'] / churn_stats['customer_count'].sum() * 100).round(1)
        
        self.segments['Churn_Risk'] = {
            'data': churn_data,
            'stats': churn_stats,
            'method': 'Churn Risk Analysis'
        }
        
        print("✓ Churn risk analysis completed")
        for risk, stats in churn_stats.iterrows():
            print(f"  {risk}: {stats['customer_count']:,} customers ({stats['customer_percentage']:.1f}%)")
        
        return churn_data
    
    def create_key_visualizations(self, output_dir):
        """Create essential visualizations"""
        print("\n=== CREATING VISUALIZATIONS ===")
        
        vis_dir = Path(output_dir) / 'visualizations'
        vis_dir.mkdir(parents=True, exist_ok=True)
        
        # 1. RFM Segment Distribution
        if 'RFM' in self.segments:
            fig, axes = plt.subplots(1, 2, figsize=(12, 5))
            rfm_stats = self.segments['RFM']['stats']
            
            # Customer distribution
            axes[0].pie(rfm_stats['customer_count'], labels=rfm_stats.index, autopct='%1.1f%%')
            axes[0].set_title('RFM Customer Distribution')
            
            # GP distribution
            axes[1].bar(range(len(rfm_stats)), rfm_stats['total_gp_sum'])
            axes[1].set_title('GP by RFM Segment')
            axes[1].set_xticks(range(len(rfm_stats)))
            axes[1].set_xticklabels(rfm_stats.index, rotation=45)
            
            plt.tight_layout()
            plt.savefig(vis_dir / 'rfm_segments.png', dpi=300, bbox_inches='tight')
            plt.close()
        
        # 2. K-means Clusters
        if 'K-Means' in self.segments:
            cluster_data = self.segments['K-Means']['data']
            
            plt.figure(figsize=(10, 6))
            for cluster in cluster_data['cluster_name'].unique():
                subset = cluster_data[cluster_data['cluster_name'] == cluster]
                plt.scatter(subset['frequency'], subset['total_gp'], label=cluster, alpha=0.7)
            
            plt.xlabel('Frequency')
            plt.ylabel('Total GP')
            plt.title('Customer Clusters: Frequency vs GP')
            plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
            plt.tight_layout()
            plt.savefig(vis_dir / 'kmeans_clusters.png', dpi=300, bbox_inches='tight')
            plt.close()
        
        # 3. Geographic Distribution
        if 'Geographic' in self.segments:
            geo_stats = self.segments['Geographic']['stats'].head(10)
            
            fig, axes = plt.subplots(1, 2, figsize=(14, 5))
            
            axes[0].bar(range(len(geo_stats)), geo_stats['customer_count'])
            axes[0].set_title('Top 10 Countries by Customer Count')
            axes[0].set_xticks(range(len(geo_stats)))
            axes[0].set_xticklabels(geo_stats.index, rotation=45)
            
            axes[1].bar(range(len(geo_stats)), geo_stats['avg_gp_per_customer'])
            axes[1].set_title('Avg GP per Customer by Country')
            axes[1].set_xticks(range(len(geo_stats)))
            axes[1].set_xticklabels(geo_stats.index, rotation=45)
            
            plt.tight_layout()
            plt.savefig(vis_dir / 'geographic_analysis.png', dpi=300, bbox_inches='tight')
            plt.close()
        
        # 4. Churn Risk Distribution
        if 'Churn_Risk' in self.segments:
            churn_stats = self.segments['Churn_Risk']['stats']
            
            fig, axes = plt.subplots(1, 2, figsize=(12, 5))
            
            axes[0].pie(churn_stats['customer_count'], labels=churn_stats.index, autopct='%1.1f%%')
            axes[0].set_title('Churn Risk Distribution')
            
            axes[1].bar(range(len(churn_stats)), churn_stats['gp_at_risk'])
            axes[1].set_title('GP at Risk by Category')
            axes[1].set_xticks(range(len(churn_stats)))
            axes[1].set_xticklabels(churn_stats.index, rotation=45)
            
            plt.tight_layout()
            plt.savefig(vis_dir / 'churn_risk.png', dpi=300, bbox_inches='tight')
            plt.close()
        
        print(f"✓ Key visualizations saved to {vis_dir}")
        return vis_dir
    
    def generate_insights_and_recommendations(self):
        """Generate business insights and actionable recommendations"""
        print("\n=== GENERATING BUSINESS INSIGHTS ===")
        
        insights = {
            'executive_summary': {
                'total_customers_analyzed': len(self.customer_features),
                'total_gp_analyzed': float(self.customer_features['total_gp'].sum()),
                'avg_gp_per_customer': float(self.customer_features['total_gp'].mean()),
                'analysis_date': datetime.now().isoformat(),
                'data_source': f'Strategic sample of {len(self.data):,} transactions'
            },
            'key_findings': [],
            'segment_insights': {},
            'recommendations': [],
            'risk_alerts': []
        }
        
        # RFM Insights
        if 'RFM' in self.segments:
            rfm_stats = self.segments['RFM']['stats']
            
            # Find top segment
            top_segment = rfm_stats.loc[rfm_stats['avg_gp_per_customer'].idxmax()]
            insights['key_findings'].append(
                f"'{top_segment.name}' is the highest-value RFM segment with ${top_segment['avg_gp_per_customer']:.2f} average GP per customer"
            )
            
            # Champions analysis
            if 'Champions' in rfm_stats.index:
                champions = rfm_stats.loc['Champions']
                insights['key_findings'].append(
                    f"Champions represent {champions['customer_percentage']:.1f}% of customers but generate {champions['gp_percentage']:.1f}% of total GP"
                )
            
            insights['segment_insights']['rfm'] = {
                'total_segments': len(rfm_stats),
                'top_segment': top_segment.name,
                'segment_distribution': rfm_stats['customer_percentage'].to_dict()
            }
        
        # K-means insights
        if 'K-Means' in self.segments:
            kmeans_stats = self.segments['K-Means']['stats']
            top_cluster = kmeans_stats.loc[kmeans_stats['avg_gp_per_customer'].idxmax()]
            
            insights['key_findings'].append(
                f"Behavioral clustering identified '{top_cluster.name}' as highest-value segment"
            )
            
            insights['segment_insights']['clustering'] = {
                'optimal_clusters': self.segments['K-Means']['optimal_k'],
                'silhouette_score': float(self.segments['K-Means']['silhouette_score']),
                'highest_value_cluster': top_cluster.name
            }
        
        # Geographic insights
        if 'Geographic' in self.segments:
            geo_stats = self.segments['Geographic']['stats']
            top_market = geo_stats.iloc[0]
            
            insights['key_findings'].append(
                f"{top_market.name} is the top market with {top_market['customer_percentage']:.1f}% of customers"
            )
            
            insights['segment_insights']['geographic'] = {
                'total_markets': len(geo_stats),
                'top_market': top_market.name,
                'top_5_markets': geo_stats.head()['customer_count'].to_dict()
            }
        
        # Churn risk insights
        if 'Churn_Risk' in self.segments:
            churn_stats = self.segments['Churn_Risk']['stats']
            high_risk = churn_stats.loc['High Risk'] if 'High Risk' in churn_stats.index else None
            
            if high_risk is not None:
                insights['risk_alerts'].append(
                    f"{high_risk['customer_count']:,} customers ({high_risk['customer_percentage']:.1f}%) are at high churn risk"
                )
                insights['risk_alerts'].append(
                    f"${high_risk['gp_at_risk']:,.2f} in GP is at high risk of churn"
                )
        
        # Strategic Recommendations
        recommendations = [
            {
                'priority': 'HIGH',
                'category': 'Revenue Protection',
                'title': 'Champions Retention Program',
                'description': 'Implement VIP treatment for Champions segment to maintain their high value',
                'action_items': [
                    'Create exclusive customer service tier',
                    'Offer premium features and early access',
                    'Regular personalized check-ins'
                ]
            },
            {
                'priority': 'HIGH',
                'category': 'Risk Mitigation',
                'title': 'Churn Prevention Campaign',
                'description': 'Target high-risk customers with retention offers',
                'action_items': [
                    'Automated email campaigns for at-risk users',
                    'Special retention offers',
                    'Proactive customer support'
                ]
            },
            {
                'priority': 'MEDIUM',
                'category': 'Growth',
                'title': 'Segment Upgrade Strategy',
                'description': 'Move customers from lower-value to higher-value segments',
                'action_items': [
                    'Identify upgrade paths between segments',
                    'Create targeted cross-sell campaigns',
                    'Monitor segment migration success'
                ]
            }
        ]
        
        insights['recommendations'] = recommendations
        
        return insights
    
    def save_comprehensive_results(self, output_path):
        """Save comprehensive analysis results"""
        print(f"\n=== SAVING RESULTS ===")
        
        output_dir = Path(output_path).parent
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate insights
        insights = self.generate_insights_and_recommendations()
        
        # Compile results
        results = {
            'analysis_metadata': {
                'generated_at': datetime.now().isoformat(),
                'sample_size': len(self.data),
                'customers_analyzed': len(self.customer_features),
                'methodologies': list(self.segments.keys()),
                'analysis_type': 'Strategic Sample Analysis'
            },
            'business_insights': insights,
            'segmentation_results': {}
        }
        
        # Add detailed segmentation results
        for method, segment_data in self.segments.items():
            if 'stats' in segment_data:
                stats_dict = {}
                for index, row in segment_data['stats'].iterrows():
                    stats_dict[str(index)] = {col: float(val) if pd.notna(val) else None 
                                            for col, val in row.items()}
                
                results['segmentation_results'][method] = {
                    'method_name': segment_data['method'],
                    'segments': stats_dict
                }
                
                if method == 'K-Means':
                    results['segmentation_results'][method].update({
                        'optimal_clusters': segment_data['optimal_k'],
                        'silhouette_score': float(segment_data['silhouette_score'])
                    })
        
        # Save to JSON
        with open(output_path, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        print(f"✓ Results saved to {output_path}")
        print(f"✓ File size: {os.path.getsize(output_path) / 1024:.1f} KB")
        
        return results
    
    def run_complete_analysis(self, output_path):
        """Run the complete optimized analysis"""
        print("="*80)
        print("OPTIMIZED CUSTOMER SEGMENTATION ANALYSIS")
        print("="*80)
        
        # Load data with sampling
        if not self.load_and_sample_data():
            return False
        
        # Feature engineering
        self.create_customer_features()
        
        # Perform segmentations
        self.perform_rfm_analysis()
        self.perform_kmeans_clustering()
        self.calculate_clv_segments()
        self.analyze_geographic_segments()
        self.identify_churn_risk()
        
        # Create visualizations
        self.create_key_visualizations(Path(output_path).parent)
        
        # Save results
        results = self.save_comprehensive_results(output_path)
        
        print("\n" + "="*80)
        print("ANALYSIS COMPLETE")
        print("="*80)
        print(f"✓ Customers analyzed: {len(self.customer_features):,}")
        print(f"✓ Segmentation methods: {len(self.segments)}")
        print(f"✓ Key findings: {len(results['business_insights']['key_findings'])}")
        print(f"✓ Recommendations: {len(results['business_insights']['recommendations'])}")
        
        return results


def main():
    """Main execution function"""
    
    # Database configuration
    db_config = {
        'host': 'localhost',
        'database': 'revolut_gp_analysis',
        'user': 'alexanderfedin',
        'port': 5432
    }
    
    # Output path
    output_path = '/Users/alexanderfedin/Projects/demos/Khmel/reports-v2/06_customer_segmentation/customer_segments_analysis.json'
    
    # Initialize with strategic sampling for performance
    analyzer = OptimizedCustomerSegmentation(db_config, sample_size=30000)
    results = analyzer.run_complete_analysis(output_path)
    
    if results:
        print("\n🎯 KEY INSIGHTS:")
        for finding in results['business_insights']['key_findings']:
            print(f"  • {finding}")
        
        print(f"\n⚠️ RISK ALERTS:")
        for alert in results['business_insights']['risk_alerts']:
            print(f"  • {alert}")
        
        return True
    else:
        print("❌ Analysis failed")
        return False


if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)