#!/usr/bin/env python3
"""
Daily Integration Pipeline
==========================

Integrates all daily data sources into the unified SOTA database:
- Daily ArXiv SOTA records
- Daily external source scraping results  
- Daily AxCell processing outputs

This is the final step that creates the comprehensive daily update.
"""

import json
import sqlite3
import logging
from datetime import datetime, timedelta
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('daily_integration.log'),
        logging.StreamHandler()
    ]
)

class DailyIntegrator:
    """Integrates all daily data sources into unified database"""
    
    def __init__(self):
        self.unified_db_path = "unified_sota_database.json"
        self.arxiv_db_path = "production_backfill_data/complete_arxiv_corpus.db"
        self.external_sources_dir = "sota-extractor/data"
        
    def integrate_daily_updates(self, target_date: str = None) -> dict:
        """
        Integrate all daily updates from yesterday
        
        Args:
            target_date: YYYY-MM-DD format, defaults to yesterday
        """
        if target_date is None:
            target_date = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
            
        logging.info(f"🔗 Starting daily integration for {target_date}")
        
        results = {
            'target_date': target_date,
            'arxiv_sota_records': 0,
            'external_records': 0,
            'deduplicated_records': 0,
            'total_unified_records': 0,
            'sources_integrated': [],
            'errors': [],
            'success': False
        }
        
        try:
            # Load existing unified database
            unified_data = self._load_unified_database()
            initial_count = len(unified_data.get('sota_records', []))
            
            # 1. Integrate ArXiv SOTA records from daily processing
            arxiv_records = self._get_daily_arxiv_records(target_date)
            if arxiv_records:
                logging.info(f"📄 Found {len(arxiv_records)} new ArXiv SOTA records")
                unified_data = self._integrate_arxiv_records(unified_data, arxiv_records)
                results['arxiv_sota_records'] = len(arxiv_records)
                results['sources_integrated'].append('arxiv_daily')
            
            # 2. Integrate external source updates
            external_records = self._get_daily_external_records(target_date)
            if external_records:
                logging.info(f"🌐 Found {len(external_records)} new external SOTA records")
                unified_data = self._integrate_external_records(unified_data, external_records)
                results['external_records'] = len(external_records)
                results['sources_integrated'].append('external_daily')
            
            # 3. Deduplicate and normalize
            unified_data = self._deduplicate_records(unified_data)
            
            # 4. Save updated unified database
            self._save_unified_database(unified_data)
            
            final_count = len(unified_data.get('sota_records', []))
            results['total_unified_records'] = final_count
            results['deduplicated_records'] = initial_count + results['arxiv_sota_records'] + results['external_records'] - final_count
            results['success'] = True
            
            logging.info(f"✅ Daily integration completed: {results}")
            
        except Exception as e:
            logging.error(f"❌ Daily integration failed: {e}")
            results['errors'].append(str(e))
            
        return results
    
    def _load_unified_database(self) -> dict:
        """Load the existing unified SOTA database"""
        try:
            if Path(self.unified_db_path).exists():
                with open(self.unified_db_path, 'r') as f:
                    data = json.load(f)
                logging.info(f"📚 Loaded unified database with {len(data.get('sota_records', []))} records")
                return data
            else:
                # Create new structure
                return {
                    'metadata': {
                        'created_at': datetime.now().isoformat(),
                        'last_updated': datetime.now().isoformat(),
                        'version': '1.0',
                        'sources': ['arxiv', 'paperswithcode', 'nlp-progress', 'eff-benchmark']
                    },
                    'sota_records': []
                }
        except Exception as e:
            logging.error(f"Error loading unified database: {e}")
            return {'metadata': {}, 'sota_records': []}
    
    def _get_daily_arxiv_records(self, target_date: str) -> list:
        """Get SOTA records from daily ArXiv processing"""
        try:
            conn = sqlite3.connect(self.arxiv_db_path)
            
            cursor = conn.execute("""
                SELECT arxiv_id, paper_title, dataset, task, metric, value, model,
                       confidence_score, extraction_source, validation_status
                FROM sota_records 
                WHERE DATE(created_at) = ?
                AND extraction_source = 'daily_processing'
            """, (target_date,))
            
            records = []
            for row in cursor.fetchall():
                record = {
                    'arxiv_id': row[0],
                    'paper_title': row[1],
                    'dataset': row[2],
                    'task': row[3],
                    'metric': row[4],
                    'value': row[5],
                    'model': row[6],
                    'confidence_score': row[7],
                    'source': 'arxiv_daily',
                    'validation_status': row[9],
                    'date_extracted': target_date
                }
                records.append(record)
            
            conn.close()
            return records
            
        except Exception as e:
            logging.error(f"Error getting daily ArXiv records: {e}")
            return []
    
    def _get_daily_external_records(self, target_date: str) -> list:
        """Get SOTA records from daily external source scraping"""
        records = []
        
        try:
            # Check for new PWC data
            pwc_file = Path(self.external_sources_dir) / "pwc_latest.json"
            if pwc_file.exists():
                modification_date = datetime.fromtimestamp(pwc_file.stat().st_mtime).strftime('%Y-%m-%d')
                if modification_date == target_date:
                    with open(pwc_file, 'r') as f:
                        pwc_data = json.load(f)
                    records.extend(self._format_pwc_records(pwc_data))
            
            # Check for new NLP Progress data
            nlp_file = Path(self.external_sources_dir) / "nlp_progress_latest.json"
            if nlp_file.exists():
                modification_date = datetime.fromtimestamp(nlp_file.stat().st_mtime).strftime('%Y-%m-%d')
                if modification_date == target_date:
                    with open(nlp_file, 'r') as f:
                        nlp_data = json.load(f)
                    records.extend(self._format_nlp_records(nlp_data))
            
            # Check for new EFF data
            eff_file = Path(self.external_sources_dir) / "eff_benchmark_latest.json"
            if eff_file.exists():
                modification_date = datetime.fromtimestamp(eff_file.stat().st_mtime).strftime('%Y-%m-%d')
                if modification_date == target_date:
                    with open(eff_file, 'r') as f:
                        eff_data = json.load(f)
                    records.extend(self._format_eff_records(eff_data))
            
            return records
            
        except Exception as e:
            logging.error(f"Error getting daily external records: {e}")
            return []
    
    def _format_pwc_records(self, pwc_data: dict) -> list:
        """Format PWC data into standardized records"""
        records = []
        try:
            for entry in pwc_data.get('entries', []):
                record = {
                    'paper_title': entry.get('paper_title', ''),
                    'dataset': entry.get('dataset', ''),
                    'task': entry.get('task', ''),
                    'metric': entry.get('metric', ''),
                    'value': entry.get('value', ''),
                    'model': entry.get('model', ''),
                    'source': 'paperswithcode',
                    'confidence_score': 0.9,
                    'validation_status': 'external_source',
                    'date_extracted': datetime.now().strftime('%Y-%m-%d')
                }
                records.append(record)
        except Exception as e:
            logging.warning(f"Error formatting PWC records: {e}")
        return records
    
    def _format_nlp_records(self, nlp_data: dict) -> list:
        """Format NLP Progress data into standardized records"""
        records = []
        try:
            for entry in nlp_data.get('results', []):
                record = {
                    'paper_title': entry.get('paper', ''),
                    'dataset': entry.get('dataset', ''),
                    'task': entry.get('task', ''),
                    'metric': entry.get('metric', ''),
                    'value': entry.get('score', ''),
                    'model': entry.get('model', ''),
                    'source': 'nlp_progress',
                    'confidence_score': 0.9,
                    'validation_status': 'external_source',
                    'date_extracted': datetime.now().strftime('%Y-%m-%d')
                }
                records.append(record)
        except Exception as e:
            logging.warning(f"Error formatting NLP records: {e}")
        return records
    
    def _format_eff_records(self, eff_data: dict) -> list:
        """Format EFF Benchmark data into standardized records"""
        records = []
        try:
            for entry in eff_data.get('benchmarks', []):
                record = {
                    'paper_title': entry.get('paper', ''),
                    'dataset': entry.get('benchmark', ''),
                    'task': entry.get('task', ''),
                    'metric': entry.get('metric', ''),
                    'value': entry.get('score', ''),
                    'model': entry.get('system', ''),
                    'source': 'eff_benchmark',
                    'confidence_score': 0.9,
                    'validation_status': 'external_source',
                    'date_extracted': datetime.now().strftime('%Y-%m-%d')
                }
                records.append(record)
        except Exception as e:
            logging.warning(f"Error formatting EFF records: {e}")
        return records
    
    def _integrate_arxiv_records(self, unified_data: dict, arxiv_records: list) -> dict:
        """Integrate ArXiv records into unified database"""
        for record in arxiv_records:
            # Add unique identifier
            record['record_id'] = f"arxiv_{record['arxiv_id']}_{len(unified_data['sota_records'])}"
            unified_data['sota_records'].append(record)
        
        return unified_data
    
    def _integrate_external_records(self, unified_data: dict, external_records: list) -> dict:
        """Integrate external records into unified database"""
        for record in external_records:
            # Add unique identifier
            record['record_id'] = f"{record['source']}_{len(unified_data['sota_records'])}"
            unified_data['sota_records'].append(record)
        
        return unified_data
    
    def _deduplicate_records(self, unified_data: dict) -> dict:
        """Remove duplicate records based on paper title, dataset, and metric"""
        seen_records = set()
        deduplicated = []
        
        for record in unified_data['sota_records']:
            # Create deduplication key
            dedup_key = (
                record.get('paper_title', '').lower().strip(),
                record.get('dataset', '').lower().strip(),
                record.get('metric', '').lower().strip()
            )
            
            if dedup_key not in seen_records and all(dedup_key):
                seen_records.add(dedup_key)
                deduplicated.append(record)
        
        unified_data['sota_records'] = deduplicated
        return unified_data
    
    def _save_unified_database(self, unified_data: dict):
        """Save the updated unified database"""
        try:
            # Update metadata
            unified_data['metadata']['last_updated'] = datetime.now().isoformat()
            unified_data['metadata']['total_records'] = len(unified_data['sota_records'])
            
            with open(self.unified_db_path, 'w') as f:
                json.dump(unified_data, f, indent=2)
            
            logging.info(f"💾 Saved unified database with {len(unified_data['sota_records'])} total records")
            
        except Exception as e:
            logging.error(f"Error saving unified database: {e}")
            raise

def main():
    """Main execution function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Daily Integration Pipeline')
    parser.add_argument('--date', help='Target date (YYYY-MM-DD), default: yesterday')
    
    args = parser.parse_args()
    
    print("🔗 DAILY INTEGRATION PIPELINE")
    print("=" * 50)
    print(f"📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    integrator = DailyIntegrator()
    results = integrator.integrate_daily_updates(args.date)
    
    print(f"\n📊 DAILY INTEGRATION RESULTS")
    print("=" * 50)
    print(f"📅 Target Date: {results['target_date']}")
    print(f"📄 ArXiv SOTA Records: {results['arxiv_sota_records']}")
    print(f"🌐 External Records: {results['external_records']}")
    print(f"🔄 Deduplicated Records: {results['deduplicated_records']}")
    print(f"📊 Total Unified Records: {results['total_unified_records']}")
    print(f"📚 Sources Integrated: {results['sources_integrated']}")
    
    if results['errors']:
        print(f"\n⚠️  Errors ({len(results['errors'])}):")
        for error in results['errors']:
            print(f"   - {error}")
    
    if results['success']:
        print(f"\n🎉 Daily integration completed successfully!")
    else:
        print(f"\n⚠️  Integration completed with errors")
        exit(1)

if __name__ == "__main__":
    main()
