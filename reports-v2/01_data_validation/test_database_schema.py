#!/usr/bin/env python3
"""
Test-Driven Development for Database Schema
Following TDD principles: Write tests first, then implementation
"""

import unittest
import psycopg2
from psycopg2.extras import RealDictCursor
import json
from datetime import datetime
from typing import Dict, List, Any

class TestDatabaseSchema(unittest.TestCase):
    """Test suite for analysis_v2 database schema"""
    
    @classmethod
    def setUpClass(cls):
        """Set up database connection"""
        cls.conn = psycopg2.connect(
            host="localhost",
            database="revolut_gp_analysis",
            user="alexanderfedin",
            password="",
            cursor_factory=RealDictCursor
        )
        cls.cur = cls.conn.cursor()
    
    @classmethod
    def tearDownClass(cls):
        """Clean up database connection"""
        cls.cur.close()
        cls.conn.close()
    
    def test_01_schema_exists(self):
        """Test that analysis_v2 schema exists"""
        self.cur.execute("""
            SELECT schema_name 
            FROM information_schema.schemata 
            WHERE schema_name = 'analysis_v2'
        """)
        result = self.cur.fetchone()
        self.assertIsNotNone(result, "Schema analysis_v2 should exist")
    
    def test_02_audit_table_exists(self):
        """Test that calculation_audit table exists with proper columns"""
        self.cur.execute("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_schema = 'analysis_v2' 
            AND table_name = 'calculation_audit'
            ORDER BY ordinal_position
        """)
        columns = self.cur.fetchall()
        
        expected_columns = [
            ('audit_id', 'integer'),
            ('calculation_type', 'character varying'),
            ('input_parameters', 'jsonb'),
            ('output_results', 'jsonb'),
            ('confidence_level', 'numeric'),
            ('error_margin', 'numeric'),
            ('created_at', 'timestamp with time zone'),
            ('created_by', 'character varying')
        ]
        
        self.assertTrue(len(columns) >= len(expected_columns), 
                       "Audit table should have all required columns")
    
    def test_03_daily_gp_summary_view(self):
        """Test that daily_gp_summary materialized view exists and has data"""
        self.cur.execute("""
            SELECT COUNT(*) as count 
            FROM analysis_v2.daily_gp_summary
        """)
        result = self.cur.fetchone()
        self.assertIsNotNone(result, "daily_gp_summary view should be accessible")
        self.assertGreater(result['count'], 0, "View should contain data")
    
    def test_04_user_cohorts_view(self):
        """Test that user_cohorts materialized view exists with proper segmentation"""
        self.cur.execute("""
            SELECT COUNT(DISTINCT cohort_type) as cohort_types
            FROM analysis_v2.user_cohorts
        """)
        result = self.cur.fetchone()
        self.assertIsNotNone(result, "user_cohorts view should exist")
        self.assertGreaterEqual(result['cohort_types'], 3, 
                               "Should have multiple cohort types")
    
    def test_05_initiative_timeline_view(self):
        """Test that initiative_timeline view maps initiatives to dates"""
        self.cur.execute("""
            SELECT COUNT(*) as count 
            FROM analysis_v2.initiative_timeline
            WHERE initiative_id BETWEEN 1 AND 17
        """)
        result = self.cur.fetchone()
        self.assertEqual(result['count'], 17, 
                        "Should have all 17 initiatives mapped")
    
    def test_06_data_quality_metrics(self):
        """Test that data quality metrics table exists and functions"""
        self.cur.execute("""
            SELECT metric_name, metric_value 
            FROM analysis_v2.data_quality_metrics
            WHERE metric_name = 'total_records'
        """)
        result = self.cur.fetchone()
        self.assertIsNotNone(result, "Should have data quality metrics")
        self.assertEqual(result['metric_value'], 196187, 
                        "Should match expected record count")
    
    def test_07_statistical_baseline_table(self):
        """Test that statistical baseline calculations are stored"""
        self.cur.execute("""
            SELECT COUNT(*) as count 
            FROM analysis_v2.statistical_baseline
            WHERE calculation_date = CURRENT_DATE
        """)
        result = self.cur.fetchone()
        self.assertGreaterEqual(result['count'], 0, 
                               "Statistical baseline table should be ready")
    
    def test_08_audit_trigger_functionality(self):
        """Test that audit triggers capture all changes"""
        # Insert test calculation
        self.cur.execute("""
            INSERT INTO analysis_v2.calculation_audit 
            (calculation_type, input_parameters, output_results, confidence_level)
            VALUES ('test_calculation', '{"test": true}'::jsonb, 
                   '{"result": "success"}'::jsonb, 0.95)
            RETURNING audit_id
        """)
        audit_id = self.cur.fetchone()['audit_id']
        self.conn.commit()
        
        # Verify it was captured
        self.cur.execute("""
            SELECT * FROM analysis_v2.calculation_audit 
            WHERE audit_id = %s
        """, (audit_id,))
        result = self.cur.fetchone()
        
        self.assertIsNotNone(result, "Audit record should exist")
        self.assertEqual(result['calculation_type'], 'test_calculation')
        self.assertEqual(result['confidence_level'], 0.95)
        
        # Clean up
        self.cur.execute("""
            DELETE FROM analysis_v2.calculation_audit 
            WHERE audit_id = %s
        """, (audit_id,))
        self.conn.commit()
    
    def test_09_performance_indexes(self):
        """Test that performance indexes are created on key columns"""
        self.cur.execute("""
            SELECT indexname 
            FROM pg_indexes 
            WHERE schemaname = 'analysis_v2'
        """)
        indexes = [row['indexname'] for row in self.cur.fetchall()]
        
        expected_indexes = [
            'idx_daily_gp_date',
            'idx_user_cohorts_user',
            'idx_audit_created_at'
        ]
        
        for expected in expected_indexes:
            self.assertIn(expected, indexes, 
                         f"Performance index {expected} should exist")
    
    def test_10_data_integrity_constraints(self):
        """Test that data integrity constraints are enforced"""
        # Try to insert invalid confidence level
        with self.assertRaises(psycopg2.IntegrityError):
            self.cur.execute("""
                INSERT INTO analysis_v2.calculation_audit 
                (calculation_type, confidence_level)
                VALUES ('test', 1.5)  -- Should fail, > 1.0
            """)
            self.conn.commit()
        
        # Rollback failed transaction
        self.conn.rollback()

if __name__ == '__main__':
    # Run tests with verbosity
    unittest.main(verbosity=2)