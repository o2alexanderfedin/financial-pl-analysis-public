#!/usr/bin/env python3
"""
Monte Carlo Simulations for Revolut GP L90D Analysis
Advanced uncertainty modeling for initiative impact estimates
"""

import pandas as pd
import numpy as np
import json
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Statistical libraries
import scipy.stats as stats
from scipy import optimize
import matplotlib.pyplot as plt
import seaborn as sns

class MonteCarloAnalyzer:
    """Monte Carlo simulations for financial impact uncertainty"""
    
    def __init__(self):
        self.results_dir = '/Users/alexanderfedin/Projects/demos/Khmel/reports-v2/intermediate_results/'
        self.simulations_dir = '/Users/alexanderfedin/Projects/demos/Khmel/reports-v2/08_monte_carlo/'
        os.makedirs(self.simulations_dir, exist_ok=True)
        
        self.initiative_data = {}
        self.simulation_results = {}
        
    def load_initiative_results(self):
        """Load all initiative impact results"""
        initiative_files = [
            f for f in os.listdir(self.results_dir) 
            if f.startswith('initiative_') and f.endswith('_impact.json')
        ]
        
        for file in initiative_files:
            initiative_num = file.split('_')[1]
            file_path = os.path.join(self.results_dir, file)
            
            try:
                with open(file_path, 'r') as f:
                    data = json.load(f)
                    self.initiative_data[f'initiative_{initiative_num}'] = data
                    print(f"✅ Loaded {file}")
            except Exception as e:
                print(f"❌ Failed to load {file}: {e}")
        
        print(f"📊 Loaded {len(self.initiative_data)} initiative analyses")
        
    def extract_financial_parameters(self, initiative_data):
        """Extract key financial parameters for simulation"""
        params = {
            'base_impact': 0,
            'confidence_interval': [0, 0],
            'standard_error': 0,
            'sample_size': 30,  # Default
            'distribution_type': 'normal'
        }
        
        # Try to extract annual impact
        if 'annual_impact_projection' in initiative_data:
            params['base_impact'] = initiative_data['annual_impact_projection']
        elif 'annual_impact_gbp' in initiative_data:
            params['base_impact'] = initiative_data['annual_impact_gbp']
        elif 'projected_annual_impact' in initiative_data:
            params['base_impact'] = initiative_data['projected_annual_impact']
        elif 'quarterly_impact_gbp' in initiative_data:
            params['base_impact'] = initiative_data['quarterly_impact_gbp'] * 4
        elif 'daily_impact_gbp' in initiative_data:
            params['base_impact'] = initiative_data['daily_impact_gbp'] * 365
        
        # Try to extract confidence intervals
        if 'confidence_interval_95' in initiative_data:
            ci = initiative_data['confidence_interval_95']
            if isinstance(ci, list) and len(ci) == 2:
                params['confidence_interval'] = ci
                # Estimate standard error from CI
                params['standard_error'] = (ci[1] - ci[0]) / (2 * 1.96)  # 95% CI
        
        # Try to extract p-value for significance assessment
        if 'statistical_tests' in initiative_data:
            tests = initiative_data['statistical_tests']
            if isinstance(tests, list):
                for test in tests:
                    if isinstance(test, dict) and 'p_value' in test:
                        params['p_value'] = test['p_value']
                        break
            elif isinstance(tests, dict) and 'p_value' in tests:
                params['p_value'] = tests['p_value']
        
        # Determine distribution type based on data characteristics
        if params['base_impact'] > 0 and params['confidence_interval'][0] > 0:
            params['distribution_type'] = 'lognormal'
        elif params['base_impact'] < 0:
            params['distribution_type'] = 'normal'  # Can be negative
        else:
            params['distribution_type'] = 'normal'
            
        return params
    
    def run_monte_carlo_simulation(self, params, n_simulations=10000):
        """Run Monte Carlo simulation for a single initiative"""
        base_impact = params['base_impact']
        std_error = params['standard_error']
        
        if std_error == 0:
            # If no standard error available, estimate from base impact
            std_error = abs(base_impact) * 0.2  # Assume 20% coefficient of variation
        
        if params['distribution_type'] == 'lognormal' and base_impact > 0:
            # For lognormal, convert to log parameters
            mu = np.log(base_impact) - 0.5 * np.log(1 + (std_error / base_impact)**2)
            sigma = np.sqrt(np.log(1 + (std_error / base_impact)**2))
            simulations = np.random.lognormal(mu, sigma, n_simulations)
        else:
            # Normal distribution
            simulations = np.random.normal(base_impact, std_error, n_simulations)
        
        # Calculate simulation statistics
        results = {
            'mean': np.mean(simulations),
            'median': np.median(simulations),
            'std': np.std(simulations),
            'min': np.min(simulations),
            'max': np.max(simulations),
            'percentiles': {
                '5': np.percentile(simulations, 5),
                '10': np.percentile(simulations, 10),
                '25': np.percentile(simulations, 25),
                '75': np.percentile(simulations, 75),
                '90': np.percentile(simulations, 90),
                '95': np.percentile(simulations, 95)
            },
            'probability_positive': np.mean(simulations > 0),
            'probability_negative': np.mean(simulations < 0),
            'value_at_risk_5': np.percentile(simulations, 5),
            'value_at_risk_1': np.percentile(simulations, 1),
            'expected_shortfall_5': np.mean(simulations[simulations <= np.percentile(simulations, 5)]),
            'simulations': simulations.tolist()  # Store for further analysis
        }
        
        return results
    
    def portfolio_simulation(self, n_simulations=10000):
        """Simulate portfolio-level impact across all initiatives"""
        print("🎯 Running portfolio-level Monte Carlo simulation...")
        
        portfolio_simulations = np.zeros(n_simulations)
        initiative_contributions = {}
        
        for initiative_name, initiative_data in self.initiative_data.items():
            params = self.extract_financial_parameters(initiative_data)
            simulation = self.run_monte_carlo_simulation(params, n_simulations)
            
            # Add to portfolio
            portfolio_simulations += np.array(simulation['simulations'])
            initiative_contributions[initiative_name] = simulation['simulations']
        
        # Portfolio-level statistics
        portfolio_results = {
            'total_initiatives': len(self.initiative_data),
            'simulation_count': n_simulations,
            'portfolio_statistics': {
                'mean_annual_impact': np.mean(portfolio_simulations),
                'median_annual_impact': np.median(portfolio_simulations),
                'std_annual_impact': np.std(portfolio_simulations),
                'min_scenario': np.min(portfolio_simulations),
                'max_scenario': np.max(portfolio_simulations),
                'percentiles': {
                    '1': np.percentile(portfolio_simulations, 1),
                    '5': np.percentile(portfolio_simulations, 5),
                    '10': np.percentile(portfolio_simulations, 10),
                    '25': np.percentile(portfolio_simulations, 25),
                    '75': np.percentile(portfolio_simulations, 75),
                    '90': np.percentile(portfolio_simulations, 90),
                    '95': np.percentile(portfolio_simulations, 95),
                    '99': np.percentile(portfolio_simulations, 99)
                }
            },
            'risk_metrics': {
                'probability_positive': np.mean(portfolio_simulations > 0),
                'probability_break_even': np.mean(np.abs(portfolio_simulations) <= 100000),  # Within £100K
                'probability_major_loss': np.mean(portfolio_simulations <= -1000000),  # £1M+ loss
                'value_at_risk_5_percent': np.percentile(portfolio_simulations, 5),
                'value_at_risk_1_percent': np.percentile(portfolio_simulations, 1),
                'expected_shortfall_5_percent': np.mean(portfolio_simulations[portfolio_simulations <= np.percentile(portfolio_simulations, 5)]),
                'conditional_value_at_risk': np.mean(portfolio_simulations[portfolio_simulations <= np.percentile(portfolio_simulations, 1)])
            },
            'initiative_contributions': {
                name: {
                    'mean_contribution': np.mean(sims),
                    'contribution_volatility': np.std(sims),
                    'correlation_with_portfolio': np.corrcoef(sims, portfolio_simulations)[0, 1]
                } for name, sims in initiative_contributions.items()
            }
        }
        
        return portfolio_results, portfolio_simulations, initiative_contributions
    
    def scenario_analysis(self, portfolio_simulations):
        """Generate specific scenario analyses"""
        scenarios = {
            'best_case': {
                'threshold': 95,
                'description': 'Top 5% of outcomes',
                'annual_impact': np.percentile(portfolio_simulations, 95),
                'probability': 0.05
            },
            'optimistic': {
                'threshold': 75,
                'description': 'Top 25% of outcomes',
                'annual_impact': np.percentile(portfolio_simulations, 75),
                'probability': 0.25
            },
            'most_likely': {
                'threshold': 50,
                'description': 'Median outcome',
                'annual_impact': np.percentile(portfolio_simulations, 50),
                'probability': 0.50
            },
            'pessimistic': {
                'threshold': 25,
                'description': 'Bottom 25% of outcomes',
                'annual_impact': np.percentile(portfolio_simulations, 25),
                'probability': 0.25
            },
            'worst_case': {
                'threshold': 5,
                'description': 'Bottom 5% of outcomes',
                'annual_impact': np.percentile(portfolio_simulations, 5),
                'probability': 0.05
            }
        }
        
        return scenarios
    
    def sensitivity_analysis(self, initiative_contributions, portfolio_simulations):
        """Analyze sensitivity of portfolio to individual initiatives"""
        sensitivity_results = {}
        
        for initiative_name, contributions in initiative_contributions.items():
            # Calculate contribution to portfolio variance
            portfolio_var = np.var(portfolio_simulations)
            contribution_var = np.var(contributions)
            
            # Correlation coefficient
            correlation = np.corrcoef(contributions, portfolio_simulations)[0, 1]
            
            # Marginal contribution to risk (component VaR)
            marginal_var = correlation * np.sqrt(contribution_var / portfolio_var)
            
            sensitivity_results[initiative_name] = {
                'variance_contribution': contribution_var / portfolio_var,
                'marginal_risk_contribution': marginal_var,
                'correlation_with_portfolio': correlation,
                'absolute_contribution': np.mean(contributions),
                'volatility_contribution': np.std(contributions)
            }
        
        return sensitivity_results
    
    def create_visualizations(self, portfolio_simulations, scenarios, initiative_contributions):
        """Create comprehensive visualization suite"""
        plt.style.use('seaborn-v0_8-darkgrid')
        
        # 1. Portfolio distribution histogram
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # Portfolio histogram
        axes[0, 0].hist(portfolio_simulations, bins=50, alpha=0.7, color='steelblue')
        axes[0, 0].axvline(np.median(portfolio_simulations), color='red', linestyle='--', label=f'Median: £{np.median(portfolio_simulations):,.0f}')
        axes[0, 0].axvline(np.percentile(portfolio_simulations, 5), color='orange', linestyle='--', label=f'5% VaR: £{np.percentile(portfolio_simulations, 5):,.0f}')
        axes[0, 0].set_title('Portfolio Annual Impact Distribution (Monte Carlo)')
        axes[0, 0].set_xlabel('Annual Impact (£)')
        axes[0, 0].set_ylabel('Frequency')
        axes[0, 0].legend()
        
        # Box plot of scenarios
        scenario_values = [scenarios[s]['annual_impact'] for s in scenarios.keys()]
        scenario_labels = list(scenarios.keys())
        axes[0, 1].boxplot([portfolio_simulations], labels=['Portfolio'])
        axes[0, 1].scatter(range(1, len(scenario_values) + 1), scenario_values, color='red', s=50)
        for i, (label, value) in enumerate(zip(scenario_labels, scenario_values)):
            axes[0, 1].annotate(f'{label}\n£{value:,.0f}', 
                              (1, value), xytext=(1.1 + i*0.1, value),
                              fontsize=8, ha='left')
        axes[0, 1].set_title('Scenario Analysis')
        axes[0, 1].set_ylabel('Annual Impact (£)')
        
        # Initiative contribution comparison
        init_names = list(initiative_contributions.keys())
        init_means = [np.mean(initiative_contributions[name]) for name in init_names]
        init_stds = [np.std(initiative_contributions[name]) for name in init_names]
        
        y_pos = np.arange(len(init_names))
        axes[1, 0].barh(y_pos, init_means, xerr=init_stds, capsize=3)
        axes[1, 0].set_yticks(y_pos)
        axes[1, 0].set_yticklabels([name.replace('initiative_', 'Init ') for name in init_names])
        axes[1, 0].set_xlabel('Mean Annual Impact (£)')
        axes[1, 0].set_title('Initiative Contributions (with uncertainty)')
        
        # Cumulative probability plot
        sorted_results = np.sort(portfolio_simulations)
        cumulative_prob = np.arange(1, len(sorted_results) + 1) / len(sorted_results)
        axes[1, 1].plot(sorted_results, cumulative_prob, 'b-', linewidth=2)
        axes[1, 1].axvline(0, color='red', linestyle='--', alpha=0.7, label='Break-even')
        axes[1, 1].set_xlabel('Annual Impact (£)')
        axes[1, 1].set_ylabel('Cumulative Probability')
        axes[1, 1].set_title('Cumulative Distribution Function')
        axes[1, 1].grid(True, alpha=0.3)
        axes[1, 1].legend()
        
        plt.tight_layout()
        plt.savefig(f'{self.simulations_dir}/monte_carlo_analysis.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✅ Visualizations saved to {self.simulations_dir}/monte_carlo_analysis.png")
    
    def run_comprehensive_analysis(self):
        """Run complete Monte Carlo analysis suite"""
        print("🎲 Starting comprehensive Monte Carlo analysis...")
        
        # Load data
        self.load_initiative_results()
        if not self.initiative_data:
            print("❌ No initiative data found!")
            return None
        
        # Individual initiative analysis
        individual_results = {}
        for name, data in self.initiative_data.items():
            print(f"📊 Analyzing {name}...")
            params = self.extract_financial_parameters(data)
            simulation = self.run_monte_carlo_simulation(params)
            individual_results[name] = {
                'parameters': params,
                'simulation_results': simulation
            }
        
        # Portfolio analysis
        portfolio_results, portfolio_sims, init_contributions = self.portfolio_simulation()
        
        # Scenario analysis
        scenarios = self.scenario_analysis(portfolio_sims)
        
        # Sensitivity analysis
        sensitivity = self.sensitivity_analysis(init_contributions, portfolio_sims)
        
        # Create visualizations
        self.create_visualizations(portfolio_sims, scenarios, init_contributions)
        
        # Compile comprehensive results
        comprehensive_results = {
            'analysis_metadata': {
                'analysis_date': datetime.now().isoformat(),
                'simulation_count': 10000,
                'total_initiatives': len(self.initiative_data),
                'methodology': 'Monte Carlo simulation with portfolio aggregation'
            },
            'individual_initiatives': individual_results,
            'portfolio_analysis': portfolio_results,
            'scenario_analysis': scenarios,
            'sensitivity_analysis': sensitivity,
            'risk_summary': {
                'expected_annual_impact': portfolio_results['portfolio_statistics']['mean_annual_impact'],
                'impact_volatility': portfolio_results['portfolio_statistics']['std_annual_impact'],
                'probability_of_success': portfolio_results['risk_metrics']['probability_positive'],
                'worst_case_5_percent': portfolio_results['risk_metrics']['value_at_risk_5_percent'],
                'best_case_5_percent': np.percentile(portfolio_sims, 95)
            },
            'executive_summary': self.generate_executive_insights(portfolio_results, scenarios, sensitivity)
        }
        
        # Save results
        output_file = f'{self.simulations_dir}/comprehensive_monte_carlo_analysis.json'
        with open(output_file, 'w') as f:
            json.dump(comprehensive_results, f, indent=2, default=str)
        
        print(f"✅ Complete Monte Carlo analysis saved to: {output_file}")
        return comprehensive_results
    
    def generate_executive_insights(self, portfolio_results, scenarios, sensitivity):
        """Generate executive-level insights"""
        expected_impact = portfolio_results['portfolio_statistics']['mean_annual_impact']
        prob_positive = portfolio_results['risk_metrics']['probability_positive']
        var_5 = portfolio_results['risk_metrics']['value_at_risk_5_percent']
        
        insights = {
            'key_findings': [],
            'risk_assessment': 'Medium',
            'recommendation': 'Proceed with caution',
            'confidence_level': 'High'
        }
        
        # Key findings based on results
        if expected_impact > 0:
            insights['key_findings'].append(f"Expected positive annual impact of £{expected_impact:,.0f}")
        else:
            insights['key_findings'].append(f"Expected annual loss of £{abs(expected_impact):,.0f}")
        
        insights['key_findings'].append(f"{prob_positive:.1%} probability of positive outcomes")
        insights['key_findings'].append(f"5% risk of losses exceeding £{abs(var_5):,.0f}")
        
        # Risk assessment
        if prob_positive > 0.7 and var_5 > -1000000:
            insights['risk_assessment'] = 'Low'
            insights['recommendation'] = 'Proceed with confidence'
        elif prob_positive > 0.5:
            insights['risk_assessment'] = 'Medium'
            insights['recommendation'] = 'Proceed with monitoring'
        else:
            insights['risk_assessment'] = 'High'
            insights['recommendation'] = 'Reconsider strategy'
        
        return insights

if __name__ == "__main__":
    analyzer = MonteCarloAnalyzer()
    results = analyzer.run_comprehensive_analysis()
    print("\n🎉 Monte Carlo analysis complete!")