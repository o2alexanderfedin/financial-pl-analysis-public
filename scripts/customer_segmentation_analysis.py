#!/usr/bin/env python3
"""
Advanced Customer Segmentation Analysis for Revolut GP L90D Data
=================================================================

This script performs comprehensive customer segmentation using multiple methodologies:
- RFM Analysis (Recency, Frequency, Monetary)
- K-means clustering on customer behavior
- Customer Lifetime Value (CLV) segmentation
- Geographic segmentation
- Plan type behavioral analysis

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
from sklearn.model_selection import cross_val_score
from scipy import stats
from datetime import datetime, timedelta
import warnings
import os
from pathlib import Path

warnings.filterwarnings('ignore')

# Set style for visualizations
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class CustomerSegmentationAnalysis:
    """
    Advanced customer segmentation analysis class
    """
    
    def __init__(self, db_config):
        self.db_config = db_config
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
    
    def load_and_examine_data(self):
        """Load data and perform initial examination"""
        print("\n=== DATA LOADING AND EXAMINATION ===")
        
        conn = self.connect_to_database()
        if not conn:
            return False
        
        # Load transaction data
        query = """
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
        ORDER BY user_id, pnl_date;
        """
        
        try:
            self.data = pd.read_sql(query, conn)
            conn.close()
            
            print(f"✓ Loaded {len(self.data):,} transactions")
            print(f"✓ Unique customers: {self.data['customer_id'].nunique():,}")
            print(f"✓ Date range: {self.data['transaction_date'].min()} to {self.data['transaction_date'].max()}")
            
            # Calculate analysis period
            if len(self.data) > 0:
                analysis_period = (pd.to_datetime(self.data['transaction_date'].max()) - pd.to_datetime(self.data['transaction_date'].min())).days
                print(f"✓ Analysis period: {analysis_period} days")
            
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
        
        # Missing values
        missing_data = self.data.isnull().sum()
        if missing_data.sum() > 0:
            print("Missing values detected:")
            for col, count in missing_data[missing_data > 0].items():
                print(f"  {col}: {count:,} ({count/len(self.data)*100:.2f}%)")
        else:
            print("✓ No missing values detected")
        
        # Data types
        print(f"\nData types:")
        for col, dtype in self.data.dtypes.items():
            print(f"  {col}: {dtype}")
        
        # Summary statistics
        print(f"\nKey statistics:")
        print(f"  GP Amount: ${self.data['gp_amount'].sum():,.2f} total")
        print(f"  Avg GP per transaction: ${self.data['gp_amount'].mean():.2f}")
        print(f"  Countries: {self.data['country'].nunique()}")
        print(f"  Product types: {self.data['product_type'].nunique()}")
        print(f"  Plan types: {self.data['plan_type'].nunique()}")
    
    def create_customer_features(self):
        """Create comprehensive customer-level features for segmentation"""
        print("\n=== CUSTOMER FEATURE ENGINEERING ===")
        
        # Convert transaction_date to datetime
        self.data['transaction_date'] = pd.to_datetime(self.data['transaction_date'])
        reference_date = self.data['transaction_date'].max()
        
        print(f"Reference date for recency calculation: {reference_date}")
        
        # Group by customer and calculate features
        customer_agg = self.data.groupby('customer_id').agg({
            'transaction_date': ['count', 'max', 'min'],
            'amount': ['sum', 'mean', 'std', 'max', 'min'],
            'gp_amount': ['sum', 'mean', 'std', 'max'],
            'product_type': 'nunique',
            'country': lambda x: x.mode().iloc[0] if not x.mode().empty else x.iloc[0],
            'plan_type': lambda x: x.mode().iloc[0] if not x.mode().empty else x.iloc[0]
        }).round(2)
        
        # Flatten column names
        customer_agg.columns = ['_'.join(col).strip() for col in customer_agg.columns]
        customer_agg = customer_agg.rename(columns={
            'transaction_date_count': 'frequency',
            'transaction_date_max': 'last_transaction_date',
            'transaction_date_min': 'first_transaction_date',
            'amount_sum': 'total_amount',
            'amount_mean': 'avg_transaction_amount',
            'amount_std': 'amount_std',
            'amount_max': 'max_transaction_amount',
            'amount_min': 'min_transaction_amount',
            'gp_amount_sum': 'total_gp',
            'gp_amount_mean': 'avg_gp_per_transaction',
            'gp_amount_std': 'gp_std',
            'gp_amount_max': 'max_gp_transaction',
            'product_type_nunique': 'product_diversity',
            'country_<lambda>': 'primary_country',
            'plan_type_<lambda>': 'primary_plan_type'
        })
        
        # Calculate recency (days since last transaction)
        customer_agg['recency'] = (reference_date - customer_agg['last_transaction_date']).dt.days
        
        # Calculate customer lifetime (days between first and last transaction)
        customer_agg['customer_lifetime_days'] = (
            customer_agg['last_transaction_date'] - customer_agg['first_transaction_date']
        ).dt.days + 1
        
        # Calculate transaction velocity (transactions per day)
        customer_agg['transaction_velocity'] = customer_agg['frequency'] / customer_agg['customer_lifetime_days']
        customer_agg['transaction_velocity'] = customer_agg['transaction_velocity'].fillna(1.0)
        
        # Fill NaN values in std columns with 0
        customer_agg['amount_std'] = customer_agg['amount_std'].fillna(0)
        customer_agg['gp_std'] = customer_agg['gp_std'].fillna(0)
        
        self.customer_features = customer_agg.reset_index()
        
        print(f"✓ Created features for {len(self.customer_features):,} customers")
        print(f"✓ Feature columns: {len(self.customer_features.columns)}")
        
        return self.customer_features
    
    def perform_rfm_analysis(self):
        """Perform RFM (Recency, Frequency, Monetary) analysis"""
        print("\n=== RFM ANALYSIS ===")
        
        if self.customer_features is None:
            print("✗ Customer features not created yet")
            return None
        
        # Create RFM scores using quintiles
        rfm_data = self.customer_features.copy()
        
        # Use percentile-based scoring instead of qcut to handle duplicates better
        def create_rfm_score(series, ascending=True):
            if ascending:
                # Higher values get higher scores
                percentiles = [0.2, 0.4, 0.6, 0.8]
                score = 1
                for p in percentiles:
                    score += (series >= series.quantile(p)).astype(int)
            else:
                # Lower values get higher scores (for recency)
                percentiles = [0.8, 0.6, 0.4, 0.2]
                score = 1
                for p in percentiles:
                    score += (series <= series.quantile(p)).astype(int)
            return score
        
        # Recency: Lower is better (more recent)
        rfm_data['R_score'] = create_rfm_score(rfm_data['recency'], ascending=False)
        
        # Frequency: Higher is better
        rfm_data['F_score'] = create_rfm_score(rfm_data['frequency'], ascending=True)
        
        # Monetary: Higher is better
        rfm_data['M_score'] = create_rfm_score(rfm_data['total_gp'], ascending=True)
        
        # Create combined RFM score
        rfm_data['RFM_score'] = (
            rfm_data['R_score'].astype(str) + 
            rfm_data['F_score'].astype(str) + 
            rfm_data['M_score'].astype(str)
        )
        
        # Calculate overall RFM score (simple average)
        rfm_data['RFM_total'] = (
            rfm_data['R_score'].astype(int) +
            rfm_data['F_score'].astype(int) +
            rfm_data['M_score'].astype(int)
        )
        
        # Define customer segments based on RFM scores
        def assign_rfm_segment(row):
            if row['RFM_total'] >= 12:
                return 'Champions'
            elif row['RFM_total'] >= 9:
                if row['R_score'] >= 4:
                    return 'Loyal Customers'
                else:
                    return 'At Risk'
            elif row['RFM_total'] >= 6:
                if row['R_score'] >= 3:
                    return 'Potential Loyalists'
                else:
                    return 'Cannot Lose Them'
            else:
                if row['R_score'] >= 3:
                    return 'New Customers'
                else:
                    return 'Lost'
        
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
        print(f"✓ Identified {len(segment_stats)} segments:")
        for segment, stats in segment_stats.iterrows():
            print(f"  {segment}: {stats['customer_count']:,} customers ({stats['customer_percentage']:.1f}%), ${stats['total_gp_sum']:,.0f} GP ({stats['gp_percentage']:.1f}%)")
        
        return rfm_data
    
    def perform_kmeans_clustering(self):
        """Perform K-means clustering with optimal cluster selection"""
        print("\n=== K-MEANS CLUSTERING ANALYSIS ===")
        
        if self.customer_features is None:
            print("✗ Customer features not created yet")
            return None
        
        # Select features for clustering
        clustering_features = [
            'frequency', 'recency', 'total_gp', 'avg_transaction_amount',
            'transaction_velocity', 'product_diversity', 'customer_lifetime_days'
        ]
        
        # Prepare data
        cluster_data = self.customer_features[clustering_features].copy()
        
        # Handle any remaining NaN values
        cluster_data = cluster_data.fillna(cluster_data.median())
        
        # Standardize features
        scaler = StandardScaler()
        scaled_data = scaler.fit_transform(cluster_data)
        
        # Find optimal number of clusters using silhouette analysis
        print("Finding optimal number of clusters...")
        silhouette_scores = []
        K_range = range(2, 11)
        
        for k in K_range:
            kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
            cluster_labels = kmeans.fit_predict(scaled_data)
            silhouette_avg = silhouette_score(scaled_data, cluster_labels)
            silhouette_scores.append(silhouette_avg)
            print(f"  k={k}: Silhouette Score = {silhouette_avg:.3f}")
        
        # Select optimal k
        optimal_k = K_range[np.argmax(silhouette_scores)]
        best_silhouette = max(silhouette_scores)
        
        print(f"✓ Optimal number of clusters: {optimal_k} (Silhouette Score: {best_silhouette:.3f})")
        
        # Perform final clustering
        final_kmeans = KMeans(n_clusters=optimal_k, random_state=42, n_init=10)
        cluster_labels = final_kmeans.fit_predict(scaled_data)
        
        # Add cluster labels to customer data
        cluster_results = self.customer_features.copy()
        cluster_results['kmeans_cluster'] = cluster_labels
        
        # Create cluster profiles
        cluster_profiles = cluster_results.groupby('kmeans_cluster')[clustering_features].mean().round(2)
        cluster_sizes = cluster_results['kmeans_cluster'].value_counts().sort_index()
        
        # Name clusters based on characteristics
        cluster_names = {}
        for cluster_id in range(optimal_k):
            profile = cluster_profiles.loc[cluster_id]
            
            # Determine cluster characteristics
            if profile['total_gp'] > cluster_profiles['total_gp'].quantile(0.75):
                if profile['frequency'] > cluster_profiles['frequency'].quantile(0.75):
                    name = 'High-Value Frequent'
                else:
                    name = 'High-Value Occasional'
            elif profile['recency'] < cluster_profiles['recency'].quantile(0.25):
                if profile['frequency'] > cluster_profiles['frequency'].median():
                    name = 'Active Regular'
                else:
                    name = 'Recently Active'
            elif profile['recency'] > cluster_profiles['recency'].quantile(0.75):
                name = 'At Risk/Inactive'
            else:
                name = 'Standard Users'
            
            cluster_names[cluster_id] = name
        
        cluster_results['cluster_name'] = cluster_results['kmeans_cluster'].map(cluster_names)
        
        # Calculate cluster statistics
        cluster_stats = cluster_results.groupby('cluster_name').agg({
            'customer_id': 'count',
            'total_gp': ['sum', 'mean'],
            'frequency': 'mean',
            'recency': 'mean',
            'avg_transaction_amount': 'mean'
        }).round(2)
        
        cluster_stats.columns = ['customer_count', 'total_gp_sum', 'avg_gp_per_customer', 'avg_frequency', 'avg_recency', 'avg_transaction_amount']
        cluster_stats['gp_percentage'] = (cluster_stats['total_gp_sum'] / cluster_stats['total_gp_sum'].sum() * 100).round(2)
        cluster_stats['customer_percentage'] = (cluster_stats['customer_count'] / cluster_stats['customer_count'].sum() * 100).round(2)
        
        self.segments['K-Means'] = {
            'data': cluster_results,
            'stats': cluster_stats,
            'profiles': cluster_profiles,
            'optimal_k': optimal_k,
            'silhouette_score': best_silhouette,
            'method': 'K-Means Clustering',
            'features_used': clustering_features
        }
        
        print("✓ K-means clustering completed")
        print(f"✓ Identified {optimal_k} clusters:")
        for cluster, stats in cluster_stats.iterrows():
            print(f"  {cluster}: {stats['customer_count']:,} customers ({stats['customer_percentage']:.1f}%), ${stats['total_gp_sum']:,.0f} GP ({stats['gp_percentage']:.1f}%)")
        
        return cluster_results
    
    def calculate_customer_lifetime_value(self):
        """Calculate Customer Lifetime Value (CLV) and create CLV-based segments"""
        print("\n=== CUSTOMER LIFETIME VALUE ANALYSIS ===")
        
        if self.customer_features is None:
            print("✗ Customer features not created yet")
            return None
        
        clv_data = self.customer_features.copy()
        
        # Calculate CLV components
        # Average Purchase Value = Total GP / Number of transactions
        clv_data['avg_purchase_value'] = clv_data['total_gp'] / clv_data['frequency']
        
        # Purchase Frequency = Number of transactions / Customer lifetime in days * 365
        clv_data['annual_purchase_frequency'] = (clv_data['frequency'] / clv_data['customer_lifetime_days']) * 365
        clv_data['annual_purchase_frequency'] = clv_data['annual_purchase_frequency'].fillna(clv_data['frequency'] * 4)  # Assume quarterly if lifetime is very short
        
        # Customer Value = Average Purchase Value * Purchase Frequency
        clv_data['annual_customer_value'] = clv_data['avg_purchase_value'] * clv_data['annual_purchase_frequency']
        
        # Estimate customer lifespan based on recency and activity
        # More sophisticated lifespan estimation
        def estimate_lifespan(row):
            if row['recency'] <= 7:  # Very recent activity
                return 3.0  # 3 years
            elif row['recency'] <= 30:  # Recent activity
                return 2.5  # 2.5 years
            elif row['recency'] <= 60:  # Moderately recent
                return 1.5  # 1.5 years
            else:  # Old activity
                return 0.5  # 0.5 years
        
        clv_data['estimated_lifespan_years'] = clv_data.apply(estimate_lifespan, axis=1)
        
        # Calculate CLV = Customer Value * Average Customer Lifespan
        clv_data['clv'] = clv_data['annual_customer_value'] * clv_data['estimated_lifespan_years']
        
        # Handle infinite and NaN values
        clv_data['clv'] = clv_data['clv'].replace([np.inf, -np.inf], np.nan)
        clv_data['clv'] = clv_data['clv'].fillna(clv_data['clv'].median())
        
        # Create CLV segments using percentile-based approach
        def assign_clv_quintile(clv_value, percentiles):
            if clv_value <= percentiles[0.2]:
                return 'Low'
            elif clv_value <= percentiles[0.4]:
                return 'Below Average'
            elif clv_value <= percentiles[0.6]:
                return 'Average'
            elif clv_value <= percentiles[0.8]:
                return 'Above Average'
            else:
                return 'High'
        
        clv_percentiles = clv_data['clv'].quantile([0.2, 0.4, 0.6, 0.8])
        clv_data['clv_quintile'] = clv_data['clv'].apply(lambda x: assign_clv_quintile(x, clv_percentiles))
        
        # More detailed CLV segmentation
        def assign_clv_segment(clv_value):
            percentiles = clv_data['clv'].quantile([0.1, 0.25, 0.5, 0.75, 0.9])
            
            if clv_value >= percentiles[0.9]:
                return 'VIP (Top 10%)'
            elif clv_value >= percentiles[0.75]:
                return 'High Value (Top 25%)'
            elif clv_value >= percentiles[0.5]:
                return 'Medium Value'
            elif clv_value >= percentiles[0.25]:
                return 'Low Value'
            else:
                return 'Minimal Value'
        
        clv_data['clv_segment'] = clv_data['clv'].apply(assign_clv_segment)
        
        # Calculate CLV segment statistics
        clv_stats = clv_data.groupby('clv_segment').agg({
            'customer_id': 'count',
            'clv': ['sum', 'mean', 'min', 'max'],
            'total_gp': ['sum', 'mean'],
            'frequency': 'mean',
            'recency': 'mean'
        }).round(2)
        
        clv_stats.columns = ['customer_count', 'total_clv', 'avg_clv', 'min_clv', 'max_clv', 'total_gp_sum', 'avg_gp', 'avg_frequency', 'avg_recency']
        clv_stats['clv_percentage'] = (clv_stats['total_clv'] / clv_stats['total_clv'].sum() * 100).round(2)
        clv_stats['customer_percentage'] = (clv_stats['customer_count'] / clv_stats['customer_count'].sum() * 100).round(2)
        
        self.segments['CLV'] = {
            'data': clv_data,
            'stats': clv_stats,
            'method': 'Customer Lifetime Value Analysis'
        }
        
        print("✓ CLV Analysis completed")
        print(f"✓ CLV segments:")
        for segment, stats in clv_stats.iterrows():
            print(f"  {segment}: {stats['customer_count']:,} customers ({stats['customer_percentage']:.1f}%), ${stats['avg_clv']:,.0f} avg CLV")
        
        return clv_data
    
    def analyze_geographic_segments(self):
        """Perform geographic segmentation analysis"""
        print("\n=== GEOGRAPHIC SEGMENTATION ANALYSIS ===")
        
        if self.customer_features is None:
            print("✗ Customer features not created yet")
            return None
        
        geo_data = self.customer_features.copy()
        
        # Geographic analysis
        geo_stats = geo_data.groupby('primary_country').agg({
            'customer_id': 'count',
            'total_gp': ['sum', 'mean'],
            'frequency': 'mean',
            'avg_transaction_amount': 'mean',
            'recency': 'mean'
        }).round(2)
        
        geo_stats.columns = ['customer_count', 'total_gp_sum', 'avg_gp_per_customer', 'avg_frequency', 'avg_transaction_amount', 'avg_recency']
        geo_stats['gp_percentage'] = (geo_stats['total_gp_sum'] / geo_stats['total_gp_sum'].sum() * 100).round(2)
        geo_stats['customer_percentage'] = (geo_stats['customer_count'] / geo_stats['customer_count'].sum() * 100).round(2)
        
        # Sort by total GP
        geo_stats = geo_stats.sort_values('total_gp_sum', ascending=False)
        
        # Categorize countries by performance
        def categorize_country(row):
            if row['avg_gp_per_customer'] > geo_stats['avg_gp_per_customer'].quantile(0.75):
                return 'High Value Market'
            elif row['avg_gp_per_customer'] > geo_stats['avg_gp_per_customer'].median():
                return 'Medium Value Market'
            else:
                return 'Low Value Market'
        
        geo_stats['market_category'] = geo_stats.apply(categorize_country, axis=1)
        
        self.segments['Geographic'] = {
            'stats': geo_stats,
            'method': 'Geographic Segmentation'
        }
        
        print("✓ Geographic segmentation completed")
        print(f"✓ Analyzed {len(geo_stats)} countries/regions")
        print("Top 5 markets by GP:")
        for country, stats in geo_stats.head().iterrows():
            print(f"  {country}: {stats['customer_count']:,} customers, ${stats['total_gp_sum']:,.0f} GP ({stats['gp_percentage']:.1f}%)")
        
        return geo_stats
    
    def analyze_plan_type_behavior(self):
        """Analyze behavioral differences across plan types"""
        print("\n=== PLAN TYPE BEHAVIORAL ANALYSIS ===")
        
        if self.customer_features is None:
            print("✗ Customer features not created yet")
            return None
        
        plan_data = self.customer_features.copy()
        
        # Plan type analysis
        plan_stats = plan_data.groupby('primary_plan_type').agg({
            'customer_id': 'count',
            'total_gp': ['sum', 'mean', 'std'],
            'frequency': ['mean', 'std'],
            'avg_transaction_amount': ['mean', 'std'],
            'recency': 'mean',
            'product_diversity': 'mean',
            'transaction_velocity': 'mean'
        }).round(2)
        
        plan_stats.columns = [
            'customer_count', 'total_gp_sum', 'avg_gp_per_customer', 'gp_std',
            'avg_frequency', 'frequency_std', 'avg_transaction_amount', 'transaction_amount_std',
            'avg_recency', 'avg_product_diversity', 'avg_transaction_velocity'
        ]
        
        plan_stats['gp_percentage'] = (plan_stats['total_gp_sum'] / plan_stats['total_gp_sum'].sum() * 100).round(2)
        plan_stats['customer_percentage'] = (plan_stats['customer_count'] / plan_stats['customer_count'].sum() * 100).round(2)
        
        # Sort by average GP per customer
        plan_stats = plan_stats.sort_values('avg_gp_per_customer', ascending=False)
        
        # Statistical significance testing between plan types
        plan_types = plan_data['primary_plan_type'].unique()
        significance_tests = {}
        
        if len(plan_types) >= 2:
            from itertools import combinations
            
            for metric in ['total_gp', 'frequency', 'avg_transaction_amount']:
                significance_tests[metric] = {}
                
                for plan1, plan2 in combinations(plan_types, 2):
                    group1 = plan_data[plan_data['primary_plan_type'] == plan1][metric]
                    group2 = plan_data[plan_data['primary_plan_type'] == plan2][metric]
                    
                    # Perform t-test
                    statistic, p_value = stats.ttest_ind(group1, group2)
                    significance_tests[metric][f"{plan1} vs {plan2}"] = {
                        'statistic': round(statistic, 3),
                        'p_value': round(p_value, 4),
                        'significant': p_value < 0.05
                    }
        
        self.segments['Plan_Type'] = {
            'stats': plan_stats,
            'significance_tests': significance_tests,
            'method': 'Plan Type Behavioral Analysis'
        }
        
        print("✓ Plan type analysis completed")
        print(f"✓ Analyzed {len(plan_stats)} plan types:")
        for plan, stats in plan_stats.iterrows():
            print(f"  {plan}: {stats['customer_count']:,} customers ({stats['customer_percentage']:.1f}%), ${stats['avg_gp_per_customer']:,.0f} avg GP")
        
        return plan_stats
    
    def identify_churn_risk(self):
        """Identify customers at risk of churn"""
        print("\n=== CHURN RISK ANALYSIS ===")
        
        if self.customer_features is None:
            print("✗ Customer features not created yet")
            return None
        
        churn_data = self.customer_features.copy()
        
        # Define churn risk factors
        def calculate_churn_risk_score(row):
            score = 0
            
            # Recency factor (higher recency = higher risk)
            if row['recency'] > 60:
                score += 4
            elif row['recency'] > 30:
                score += 2
            elif row['recency'] > 14:
                score += 1
            
            # Frequency factor (lower frequency = higher risk)
            freq_percentile = (churn_data['frequency'] <= row['frequency']).mean()
            if freq_percentile < 0.25:
                score += 3
            elif freq_percentile < 0.5:
                score += 1
            
            # GP trend factor (lower recent GP = higher risk)
            gp_percentile = (churn_data['total_gp'] <= row['total_gp']).mean()
            if gp_percentile < 0.25:
                score += 2
            
            # Transaction velocity factor
            velocity_percentile = (churn_data['transaction_velocity'] <= row['transaction_velocity']).mean()
            if velocity_percentile < 0.25:
                score += 2
            
            return score
        
        churn_data['churn_risk_score'] = churn_data.apply(calculate_churn_risk_score, axis=1)
        
        # Categorize churn risk
        def categorize_churn_risk(score):
            if score >= 7:
                return 'High Risk'
            elif score >= 4:
                return 'Medium Risk'
            elif score >= 2:
                return 'Low Risk'
            else:
                return 'Safe'
        
        churn_data['churn_risk_category'] = churn_data['churn_risk_score'].apply(categorize_churn_risk)
        
        # Calculate churn risk statistics
        churn_stats = churn_data.groupby('churn_risk_category').agg({
            'customer_id': 'count',
            'total_gp': ['sum', 'mean'],
            'frequency': 'mean',
            'recency': 'mean',
            'churn_risk_score': 'mean'
        }).round(2)
        
        churn_stats.columns = ['customer_count', 'total_gp_sum', 'avg_gp_per_customer', 'avg_frequency', 'avg_recency', 'avg_risk_score']
        churn_stats['customer_percentage'] = (churn_stats['customer_count'] / churn_stats['customer_count'].sum() * 100).round(2)
        churn_stats['gp_at_risk'] = churn_stats['total_gp_sum']
        churn_stats['gp_percentage'] = (churn_stats['total_gp_sum'] / churn_stats['total_gp_sum'].sum() * 100).round(2)
        
        # Reorder by risk level
        risk_order = ['High Risk', 'Medium Risk', 'Low Risk', 'Safe']
        churn_stats = churn_stats.reindex([cat for cat in risk_order if cat in churn_stats.index])
        
        self.segments['Churn_Risk'] = {
            'data': churn_data,
            'stats': churn_stats,
            'method': 'Churn Risk Analysis'
        }
        
        print("✓ Churn risk analysis completed")
        print(f"✓ Risk distribution:")
        for risk_cat, stats in churn_stats.iterrows():
            print(f"  {risk_cat}: {stats['customer_count']:,} customers ({stats['customer_percentage']:.1f}%), ${stats['total_gp_sum']:,.0f} GP at risk")
        
        return churn_data
    
    def create_visualizations(self, output_dir):
        """Create comprehensive visualization plots"""
        print("\n=== CREATING VISUALIZATIONS ===")
        
        vis_dir = Path(output_dir) / 'visualizations'
        vis_dir.mkdir(parents=True, exist_ok=True)
        
        # Set up the plotting style
        plt.style.use('default')
        
        # 1. RFM Analysis Visualization
        if 'RFM' in self.segments:
            fig, axes = plt.subplots(2, 2, figsize=(15, 12))
            fig.suptitle('RFM Analysis Results', fontsize=16, fontweight='bold')
            
            rfm_data = self.segments['RFM']['data']
            rfm_stats = self.segments['RFM']['stats']
            
            # RFM segment distribution
            axes[0, 0].pie(rfm_stats['customer_count'], labels=rfm_stats.index, autopct='%1.1f%%')
            axes[0, 0].set_title('Customer Distribution by RFM Segment')
            
            # GP distribution by segment
            axes[0, 1].bar(range(len(rfm_stats)), rfm_stats['total_gp_sum'] / 1000)
            axes[0, 1].set_title('Total GP by Segment (thousands)')
            axes[0, 1].set_xticks(range(len(rfm_stats)))
            axes[0, 1].set_xticklabels(rfm_stats.index, rotation=45)
            
            # RFM scatter plot
            scatter = axes[1, 0].scatter(rfm_data['recency'], rfm_data['total_gp'], 
                                       c=rfm_data['frequency'], alpha=0.6, cmap='viridis')
            axes[1, 0].set_xlabel('Recency (days)')
            axes[1, 0].set_ylabel('Total GP')
            axes[1, 0].set_title('Customer Distribution: Recency vs GP (colored by Frequency)')
            plt.colorbar(scatter, ax=axes[1, 0])
            
            # Average metrics by segment
            metrics = rfm_stats[['avg_frequency', 'avg_recency', 'avg_gp_per_customer']].T
            axes[1, 1].imshow(metrics.values, cmap='YlOrRd', aspect='auto')
            axes[1, 1].set_xticks(range(len(rfm_stats)))
            axes[1, 1].set_xticklabels(rfm_stats.index, rotation=45)
            axes[1, 1].set_yticks(range(len(metrics)))
            axes[1, 1].set_yticklabels(metrics.index)
            axes[1, 1].set_title('RFM Metrics Heatmap')
            
            plt.tight_layout()
            plt.savefig(vis_dir / 'rfm_analysis.png', dpi=300, bbox_inches='tight')
            plt.close()
        
        # 2. K-means Clustering Visualization
        if 'K-Means' in self.segments:
            fig, axes = plt.subplots(2, 2, figsize=(15, 12))
            fig.suptitle('K-Means Clustering Results', fontsize=16, fontweight='bold')
            
            cluster_data = self.segments['K-Means']['data']
            cluster_stats = self.segments['K-Means']['stats']
            
            # Cluster distribution
            axes[0, 0].pie(cluster_stats['customer_count'], labels=cluster_stats.index, autopct='%1.1f%%')
            axes[0, 0].set_title('Customer Distribution by Cluster')
            
            # Cluster profiles radar chart (simplified as bar chart)
            profiles = self.segments['K-Means']['profiles']
            x = np.arange(len(profiles.columns))
            width = 0.8 / len(profiles)
            
            for i, (cluster, values) in enumerate(profiles.iterrows()):
                axes[0, 1].bar(x + i * width, values.values, width, 
                              label=f'Cluster {cluster}', alpha=0.8)
            
            axes[0, 1].set_xlabel('Features')
            axes[0, 1].set_ylabel('Standardized Values')
            axes[0, 1].set_title('Cluster Profiles')
            axes[0, 1].set_xticks(x + width * (len(profiles) - 1) / 2)
            axes[0, 1].set_xticklabels(profiles.columns, rotation=45)
            axes[0, 1].legend()
            
            # Scatter plot: Frequency vs GP
            for cluster in cluster_data['cluster_name'].unique():
                cluster_subset = cluster_data[cluster_data['cluster_name'] == cluster]
                axes[1, 0].scatter(cluster_subset['frequency'], cluster_subset['total_gp'],
                                 label=cluster, alpha=0.6)
            
            axes[1, 0].set_xlabel('Frequency')
            axes[1, 0].set_ylabel('Total GP')
            axes[1, 0].set_title('Clusters: Frequency vs Total GP')
            axes[1, 0].legend()
            
            # GP distribution by cluster
            axes[1, 1].bar(range(len(cluster_stats)), cluster_stats['total_gp_sum'] / 1000)
            axes[1, 1].set_title('Total GP by Cluster (thousands)')
            axes[1, 1].set_xticks(range(len(cluster_stats)))
            axes[1, 1].set_xticklabels(cluster_stats.index, rotation=45)
            
            plt.tight_layout()
            plt.savefig(vis_dir / 'kmeans_clustering.png', dpi=300, bbox_inches='tight')
            plt.close()
        
        # 3. CLV Analysis Visualization
        if 'CLV' in self.segments:
            fig, axes = plt.subplots(2, 2, figsize=(15, 12))
            fig.suptitle('Customer Lifetime Value Analysis', fontsize=16, fontweight='bold')
            
            clv_data = self.segments['CLV']['data']
            clv_stats = self.segments['CLV']['stats']
            
            # CLV distribution histogram
            axes[0, 0].hist(clv_data['clv'], bins=50, alpha=0.7, edgecolor='black')
            axes[0, 0].set_xlabel('Customer Lifetime Value')
            axes[0, 0].set_ylabel('Number of Customers')
            axes[0, 0].set_title('CLV Distribution')
            
            # CLV segments pie chart
            axes[0, 1].pie(clv_stats['customer_count'], labels=clv_stats.index, autopct='%1.1f%%')
            axes[0, 1].set_title('Customer Distribution by CLV Segment')
            
            # CLV vs Current GP scatter
            scatter = axes[1, 0].scatter(clv_data['total_gp'], clv_data['clv'], 
                                       alpha=0.6, c=clv_data['frequency'], cmap='viridis')
            axes[1, 0].set_xlabel('Current Total GP')
            axes[1, 0].set_ylabel('Predicted CLV')
            axes[1, 0].set_title('Current GP vs Predicted CLV (colored by Frequency)')
            plt.colorbar(scatter, ax=axes[1, 0])
            
            # Average CLV by segment
            axes[1, 1].bar(range(len(clv_stats)), clv_stats['avg_clv'])
            axes[1, 1].set_title('Average CLV by Segment')
            axes[1, 1].set_xticks(range(len(clv_stats)))
            axes[1, 1].set_xticklabels(clv_stats.index, rotation=45)
            axes[1, 1].set_ylabel('Average CLV')
            
            plt.tight_layout()
            plt.savefig(vis_dir / 'clv_analysis.png', dpi=300, bbox_inches='tight')
            plt.close()
        
        # 4. Geographic Analysis Visualization
        if 'Geographic' in self.segments:
            fig, axes = plt.subplots(2, 2, figsize=(15, 12))
            fig.suptitle('Geographic Segmentation Analysis', fontsize=16, fontweight='bold')
            
            geo_stats = self.segments['Geographic']['stats']
            top_countries = geo_stats.head(10)  # Top 10 countries
            
            # Customer distribution by country
            axes[0, 0].bar(range(len(top_countries)), top_countries['customer_count'])
            axes[0, 0].set_title('Customer Count by Top 10 Countries')
            axes[0, 0].set_xticks(range(len(top_countries)))
            axes[0, 0].set_xticklabels(top_countries.index, rotation=45)
            axes[0, 0].set_ylabel('Number of Customers')
            
            # GP distribution by country
            axes[0, 1].bar(range(len(top_countries)), top_countries['total_gp_sum'] / 1000)
            axes[0, 1].set_title('Total GP by Top 10 Countries (thousands)')
            axes[0, 1].set_xticks(range(len(top_countries)))
            axes[0, 1].set_xticklabels(top_countries.index, rotation=45)
            axes[0, 1].set_ylabel('Total GP (thousands)')
            
            # Average GP per customer by country
            axes[1, 0].bar(range(len(top_countries)), top_countries['avg_gp_per_customer'])
            axes[1, 0].set_title('Average GP per Customer by Country')
            axes[1, 0].set_xticks(range(len(top_countries)))
            axes[1, 0].set_xticklabels(top_countries.index, rotation=45)
            axes[1, 0].set_ylabel('Average GP per Customer')
            
            # Market category distribution
            market_dist = geo_stats['market_category'].value_counts()
            axes[1, 1].pie(market_dist.values, labels=market_dist.index, autopct='%1.1f%%')
            axes[1, 1].set_title('Distribution by Market Category')
            
            plt.tight_layout()
            plt.savefig(vis_dir / 'geographic_analysis.png', dpi=300, bbox_inches='tight')
            plt.close()
        
        # 5. Churn Risk Analysis Visualization
        if 'Churn_Risk' in self.segments:
            fig, axes = plt.subplots(2, 2, figsize=(15, 12))
            fig.suptitle('Churn Risk Analysis', fontsize=16, fontweight='bold')
            
            churn_data = self.segments['Churn_Risk']['data']
            churn_stats = self.segments['Churn_Risk']['stats']
            
            # Risk distribution
            axes[0, 0].pie(churn_stats['customer_count'], labels=churn_stats.index, autopct='%1.1f%%')
            axes[0, 0].set_title('Customer Distribution by Risk Category')
            
            # GP at risk
            axes[0, 1].bar(range(len(churn_stats)), churn_stats['gp_at_risk'] / 1000)
            axes[0, 1].set_title('GP at Risk by Category (thousands)')
            axes[0, 1].set_xticks(range(len(churn_stats)))
            axes[0, 1].set_xticklabels(churn_stats.index, rotation=45)
            axes[0, 1].set_ylabel('GP at Risk (thousands)')
            
            # Risk score distribution
            axes[1, 0].hist(churn_data['churn_risk_score'], bins=range(12), alpha=0.7, edgecolor='black')
            axes[1, 0].set_xlabel('Churn Risk Score')
            axes[1, 0].set_ylabel('Number of Customers')
            axes[1, 0].set_title('Churn Risk Score Distribution')
            
            # Recency vs Frequency colored by risk
            risk_colors = {'High Risk': 'red', 'Medium Risk': 'orange', 'Low Risk': 'yellow', 'Safe': 'green'}
            for risk_cat in churn_data['churn_risk_category'].unique():
                risk_subset = churn_data[churn_data['churn_risk_category'] == risk_cat]
                axes[1, 1].scatter(risk_subset['recency'], risk_subset['frequency'],
                                 label=risk_cat, alpha=0.6, 
                                 color=risk_colors.get(risk_cat, 'blue'))
            
            axes[1, 1].set_xlabel('Recency (days)')
            axes[1, 1].set_ylabel('Frequency')
            axes[1, 1].set_title('Recency vs Frequency by Risk Category')
            axes[1, 1].legend()
            
            plt.tight_layout()
            plt.savefig(vis_dir / 'churn_risk_analysis.png', dpi=300, bbox_inches='tight')
            plt.close()
        
        print(f"✓ Visualizations saved to {vis_dir}")
        return vis_dir
    
    def generate_business_insights(self):
        """Generate comprehensive business insights and recommendations"""
        print("\n=== GENERATING BUSINESS INSIGHTS ===")
        
        insights = {
            'executive_summary': {},
            'segment_insights': {},
            'recommendations': {},
            'risk_analysis': {},
            'opportunities': {}
        }
        
        # Executive Summary
        total_customers = len(self.customer_features)
        total_gp = self.customer_features['total_gp'].sum()
        avg_gp_per_customer = self.customer_features['total_gp'].mean()
        
        insights['executive_summary'] = {
            'total_customers': int(total_customers),
            'total_gp': float(total_gp),
            'avg_gp_per_customer': float(avg_gp_per_customer),
            'analysis_date': datetime.now().isoformat(),
            'key_findings': []
        }
        
        # RFM Insights
        if 'RFM' in self.segments:
            rfm_stats = self.segments['RFM']['stats']
            
            champions = rfm_stats.loc['Champions'] if 'Champions' in rfm_stats.index else None
            at_risk = rfm_stats.loc['At Risk'] if 'At Risk' in rfm_stats.index else None
            
            rfm_insights = {
                'methodology': 'RFM Analysis (Recency, Frequency, Monetary)',
                'total_segments': len(rfm_stats),
                'top_segment': {
                    'name': rfm_stats.iloc[0].name,
                    'customers': int(rfm_stats.iloc[0]['customer_count']),
                    'gp_share': float(rfm_stats.iloc[0]['gp_percentage'])
                }
            }
            
            if champions is not None:
                rfm_insights['champions'] = {
                    'count': int(champions['customer_count']),
                    'percentage': float(champions['customer_percentage']),
                    'avg_gp': float(champions['avg_gp_per_customer']),
                    'total_gp': float(champions['total_gp_sum'])
                }
                
                insights['executive_summary']['key_findings'].append(
                    f"Champions segment represents {champions['customer_percentage']:.1f}% of customers but generates {champions['gp_percentage']:.1f}% of total GP"
                )
            
            if at_risk is not None:
                rfm_insights['at_risk'] = {
                    'count': int(at_risk['customer_count']),
                    'percentage': float(at_risk['customer_percentage']),
                    'gp_at_risk': float(at_risk['total_gp_sum'])
                }
            
            insights['segment_insights']['rfm'] = rfm_insights
        
        # K-Means Insights
        if 'K-Means' in self.segments:
            kmeans_stats = self.segments['K-Means']['stats']
            kmeans_data = self.segments['K-Means']['data']
            
            # Find highest value segment
            top_cluster = kmeans_stats.loc[kmeans_stats['avg_gp_per_customer'].idxmax()]
            
            kmeans_insights = {
                'methodology': 'K-Means Clustering',
                'optimal_clusters': int(self.segments['K-Means']['optimal_k']),
                'silhouette_score': float(self.segments['K-Means']['silhouette_score']),
                'features_used': self.segments['K-Means']['features_used'],
                'highest_value_segment': {
                    'name': top_cluster.name,
                    'avg_gp': float(top_cluster['avg_gp_per_customer']),
                    'customer_count': int(top_cluster['customer_count']),
                    'characteristics': 'Statistical clustering based on behavioral patterns'
                }
            }
            
            insights['segment_insights']['kmeans'] = kmeans_insights
            insights['executive_summary']['key_findings'].append(
                f"Behavioral clustering identified {top_cluster.name} as highest-value segment with ${top_cluster['avg_gp_per_customer']:,.0f} average GP"
            )
        
        # CLV Insights
        if 'CLV' in self.segments:
            clv_stats = self.segments['CLV']['stats']
            
            vip_segment = clv_stats.loc['VIP (Top 10%)'] if 'VIP (Top 10%)' in clv_stats.index else None
            
            clv_insights = {
                'methodology': 'Customer Lifetime Value Analysis',
                'total_segments': len(clv_stats),
            }
            
            if vip_segment is not None:
                clv_insights['vip_customers'] = {
                    'count': int(vip_segment['customer_count']),
                    'avg_clv': float(vip_segment['avg_clv']),
                    'total_clv': float(vip_segment['total_clv']),
                    'clv_percentage': float(vip_segment['clv_percentage'])
                }
                
                insights['executive_summary']['key_findings'].append(
                    f"VIP customers (top 10%) have average CLV of ${vip_segment['avg_clv']:,.0f} and represent {vip_segment['clv_percentage']:.1f}% of total CLV"
                )
            
            insights['segment_insights']['clv'] = clv_insights
        
        # Geographic Insights
        if 'Geographic' in self.segments:
            geo_stats = self.segments['Geographic']['stats']
            
            top_market = geo_stats.iloc[0]
            high_value_markets = geo_stats[geo_stats['market_category'] == 'High Value Market']
            
            geo_insights = {
                'methodology': 'Geographic Segmentation',
                'total_markets': len(geo_stats),
                'top_market': {
                    'country': top_market.name,
                    'customers': int(top_market['customer_count']),
                    'total_gp': float(top_market['total_gp_sum']),
                    'avg_gp_per_customer': float(top_market['avg_gp_per_customer'])
                },
                'high_value_markets': len(high_value_markets),
                'market_categories': geo_stats['market_category'].value_counts().to_dict()
            }
            
            insights['segment_insights']['geographic'] = geo_insights
            insights['executive_summary']['key_findings'].append(
                f"{top_market.name} is the top market with {top_market['gp_percentage']:.1f}% of total GP from {top_market['customer_percentage']:.1f}% of customers"
            )
        
        # Churn Risk Analysis
        if 'Churn_Risk' in self.segments:
            churn_stats = self.segments['Churn_Risk']['stats']
            
            high_risk = churn_stats.loc['High Risk'] if 'High Risk' in churn_stats.index else None
            medium_risk = churn_stats.loc['Medium Risk'] if 'Medium Risk' in churn_stats.index else None
            
            total_at_risk = 0
            gp_at_risk = 0
            
            if high_risk is not None:
                total_at_risk += high_risk['customer_count']
                gp_at_risk += high_risk['gp_at_risk']
            
            if medium_risk is not None:
                total_at_risk += medium_risk['customer_count']
                gp_at_risk += medium_risk['gp_at_risk']
            
            churn_insights = {
                'methodology': 'Churn Risk Scoring',
                'customers_at_risk': int(total_at_risk),
                'percentage_at_risk': float(total_at_risk / total_customers * 100),
                'gp_at_risk': float(gp_at_risk),
                'risk_distribution': churn_stats['customer_count'].to_dict()
            }
            
            insights['risk_analysis']['churn'] = churn_insights
            insights['executive_summary']['key_findings'].append(
                f"{total_at_risk:,} customers ({total_at_risk/total_customers*100:.1f}%) are at medium-to-high churn risk, representing ${gp_at_risk:,.0f} in potential GP loss"
            )
        
        # Strategic Recommendations
        recommendations = []
        
        # High-value segment focus
        if 'RFM' in self.segments and 'Champions' in self.segments['RFM']['stats'].index:
            champions_stats = self.segments['RFM']['stats'].loc['Champions']
            recommendations.append({
                'category': 'Revenue Optimization',
                'priority': 'High',
                'recommendation': 'Focus retention efforts on Champions segment',
                'rationale': f"Champions represent {champions_stats['customer_percentage']:.1f}% of customers but generate {champions_stats['gp_percentage']:.1f}% of GP",
                'action_items': [
                    'Implement VIP customer service tier',
                    'Offer exclusive products and features',
                    'Create loyalty rewards program',
                    'Regular check-ins and personalized offers'
                ]
            })
        
        # Churn prevention
        if 'Churn_Risk' in self.segments:
            recommendations.append({
                'category': 'Risk Mitigation',
                'priority': 'High',
                'recommendation': 'Implement targeted churn prevention program',
                'rationale': f"{total_at_risk:,} customers at risk of churning",
                'action_items': [
                    'Automated email campaigns for at-risk customers',
                    'Special offers to re-engage inactive users',
                    'Proactive customer support outreach',
                    'Win-back campaigns for high-value at-risk customers'
                ]
            })
        
        # Geographic expansion
        if 'Geographic' in self.segments:
            high_value_markets = geo_stats[geo_stats['market_category'] == 'High Value Market']
            if len(high_value_markets) > 0:
                recommendations.append({
                    'category': 'Market Expansion',
                    'priority': 'Medium',
                    'recommendation': 'Focus expansion on high-value geographic markets',
                    'rationale': f"High-value markets show {high_value_markets['avg_gp_per_customer'].mean():.0f} average GP per customer",
                    'action_items': [
                        'Increase marketing spend in high-value markets',
                        'Localize product offerings for top markets',
                        'Analyze successful market characteristics for replication',
                        'Consider partnerships in high-potential regions'
                    ]
                })
        
        # CLV optimization
        if 'CLV' in self.segments:
            recommendations.append({
                'category': 'Customer Development',
                'priority': 'Medium',
                'recommendation': 'Develop CLV-based customer journey optimization',
                'rationale': 'Significant variation in predicted customer lifetime value across segments',
                'action_items': [
                    'Create targeted onboarding for high-CLV potential customers',
                    'Develop upselling strategies based on CLV predictions',
                    'Optimize marketing spend allocation by CLV segments',
                    'Monitor and update CLV models regularly'
                ]
            })
        
        insights['recommendations'] = recommendations
        
        # Opportunity Analysis
        opportunities = []
        
        # Segment migration opportunities
        if 'RFM' in self.segments:
            rfm_stats = self.segments['RFM']['stats']
            
            if 'Potential Loyalists' in rfm_stats.index:
                pot_loyal = rfm_stats.loc['Potential Loyalists']
                opportunities.append({
                    'type': 'Segment Upgrade',
                    'description': 'Convert Potential Loyalists to Champions',
                    'potential_customers': int(pot_loyal['customer_count']),
                    'estimated_gp_uplift': float(pot_loyal['customer_count'] * (
                        rfm_stats.loc['Champions', 'avg_gp_per_customer'] - pot_loyal['avg_gp_per_customer']
                    )) if 'Champions' in rfm_stats.index else 0
                })
        
        # Cross-selling opportunities
        low_diversity = self.customer_features[self.customer_features['product_diversity'] == 1]
        if len(low_diversity) > 0:
            opportunities.append({
                'type': 'Cross-selling',
                'description': 'Increase product diversity for single-product customers',
                'potential_customers': len(low_diversity),
                'avg_current_gp': float(low_diversity['total_gp'].mean()),
                'rationale': 'Customers using only one product type have expansion potential'
            })
        
        insights['opportunities'] = opportunities
        
        return insights
    
    def save_comprehensive_analysis(self, output_path):
        """Save comprehensive analysis results to JSON file"""
        print(f"\n=== SAVING COMPREHENSIVE ANALYSIS ===")
        
        # Ensure output directory exists
        output_dir = Path(output_path).parent
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Prepare comprehensive results
        analysis_results = {
            'analysis_metadata': {
                'generated_at': datetime.now().isoformat(),
                'total_customers': len(self.customer_features),
                'total_transactions': len(self.data),
                'analysis_period': '90 days',
                'methodologies_used': list(self.segments.keys())
            },
            'data_summary': {
                'customer_count': int(len(self.customer_features)),
                'total_gp': float(self.customer_features['total_gp'].sum()),
                'avg_gp_per_customer': float(self.customer_features['total_gp'].mean()),
                'median_gp_per_customer': float(self.customer_features['total_gp'].median()),
                'avg_frequency': float(self.customer_features['frequency'].mean()),
                'avg_recency': float(self.customer_features['recency'].mean()),
                'countries': int(self.customer_features['primary_country'].nunique()),
                'plan_types': int(self.customer_features['primary_plan_type'].nunique())
            },
            'segmentation_results': {},
            'business_insights': self.generate_business_insights(),
            'statistical_validation': {}
        }
        
        # Add detailed segmentation results
        for method, segment_data in self.segments.items():
            if 'stats' in segment_data:
                # Convert DataFrame to JSON-serializable format
                stats_dict = {}
                for index, row in segment_data['stats'].iterrows():
                    stats_dict[str(index)] = {col: float(val) if pd.notna(val) else None 
                                            for col, val in row.items()}
                
                analysis_results['segmentation_results'][method] = {
                    'method': segment_data['method'],
                    'segment_count': len(segment_data['stats']),
                    'segments': stats_dict
                }
                
                # Add method-specific details
                if method == 'K-Means' and 'optimal_k' in segment_data:
                    analysis_results['segmentation_results'][method].update({
                        'optimal_clusters': int(segment_data['optimal_k']),
                        'silhouette_score': float(segment_data['silhouette_score']),
                        'features_used': segment_data['features_used']
                    })
                
                if method == 'Plan_Type' and 'significance_tests' in segment_data:
                    analysis_results['segmentation_results'][method]['significance_tests'] = segment_data['significance_tests']
        
        # Add statistical validation metrics
        if 'K-Means' in self.segments:
            analysis_results['statistical_validation']['clustering_quality'] = {
                'silhouette_score': float(self.segments['K-Means']['silhouette_score']),
                'optimal_k': int(self.segments['K-Means']['optimal_k']),
                'interpretation': 'Silhouette score > 0.3 indicates reasonable clustering'
            }
        
        # Save to JSON file
        with open(output_path, 'w') as f:
            json.dump(analysis_results, f, indent=2, default=str)
        
        print(f"✓ Comprehensive analysis saved to {output_path}")
        print(f"✓ File size: {os.path.getsize(output_path) / 1024:.1f} KB")
        
        return analysis_results
    
    def run_complete_analysis(self, output_path):
        """Run the complete customer segmentation analysis"""
        print("="*80)
        print("ADVANCED CUSTOMER SEGMENTATION ANALYSIS")
        print("="*80)
        
        # Step 1: Load and examine data
        if not self.load_and_examine_data():
            return False
        
        # Step 2: Create customer features
        self.create_customer_features()
        
        # Step 3: Perform all segmentation analyses
        self.perform_rfm_analysis()
        self.perform_kmeans_clustering()
        self.calculate_customer_lifetime_value()
        self.analyze_geographic_segments()
        self.analyze_plan_type_behavior()
        self.identify_churn_risk()
        
        # Step 4: Create visualizations
        self.create_visualizations(Path(output_path).parent)
        
        # Step 5: Save comprehensive analysis
        results = self.save_comprehensive_analysis(output_path)
        
        print("\n" + "="*80)
        print("ANALYSIS COMPLETE")
        print("="*80)
        print(f"✓ Total customers analyzed: {len(self.customer_features):,}")
        print(f"✓ Segmentation methods applied: {len(self.segments)}")
        print(f"✓ Results saved to: {output_path}")
        print(f"✓ Visualizations created in: {Path(output_path).parent / 'visualizations'}")
        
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
    
    # Initialize and run analysis
    analyzer = CustomerSegmentationAnalysis(db_config)
    results = analyzer.run_complete_analysis(output_path)
    
    if results:
        print("\n🎯 KEY INSIGHTS:")
        for finding in results['business_insights']['executive_summary']['key_findings'][:3]:
            print(f"  • {finding}")
        
        print(f"\n📊 RECOMMENDATIONS: {len(results['business_insights']['recommendations'])} strategic recommendations generated")
        print(f"📈 OPPORTUNITIES: {len(results['business_insights']['opportunities'])} growth opportunities identified")
        
        return True
    else:
        print("❌ Analysis failed")
        return False


if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)