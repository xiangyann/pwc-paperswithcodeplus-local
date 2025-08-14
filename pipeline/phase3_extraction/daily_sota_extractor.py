#!/usr/bin/env python3
"""
Daily SOTA-Extractor Scheduler
===============================

Automates the daily execution of SOTA-extractor to pull fresh data
from external sources (PWC, NLP-Progress, EFF, etc.)
"""

import subprocess
import logging
import json
import sys
import os
from datetime import datetime
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('daily_sota_extractor.log'),
        logging.StreamHandler()
    ]
)

class DailySOTAExtractor:
    """Daily automation for SOTA-extractor external source scraping"""
    
    def __init__(self):
        self.sota_extractor_path = "/Users/sugiv/vscode_home/pwc/sota-extractor"
        self.output_dir = "daily_sota_updates"
        self.setup_directories()
        
    def setup_directories(self):
        """Setup required directories"""
        Path(self.output_dir).mkdir(exist_ok=True)
        
    def run_daily_extraction(self) -> dict:
        """Execute daily SOTA extraction from all external sources"""
        logging.info("🚀 Starting daily SOTA extraction")
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'sources_processed': [],
            'records_found': 0,
            'errors': [],
            'success': False
        }
        
        try:
            # Change to SOTA-extractor directory
            os.chdir(self.sota_extractor_path)
            
            # List of actually working scrapers (verified operational)
            scrapers = [
                'eff',              # 54 tasks - Electronic Frontier Foundation
                'nlp-progress',     # 31 tasks - NLP Progress Repository  
                'reddit',           # 12 tasks - Reddit ML Community
                'ogb',              # 3 tasks - Open Graph Benchmark
                'squad',            # 1 task - Reading Comprehension
                'coqa'              # 1 task - Conversational QA
            ]
            
            for scraper in scrapers:
                logging.info(f"📊 Running scraper: {scraper}")
                
                try:
                    scraper_results = self._run_scraper(scraper)
                    results['sources_processed'].append({
                        'scraper': scraper,
                        'status': 'success',
                        'records': scraper_results.get('records', 0)
                    })
                    results['records_found'] += scraper_results.get('records', 0)
                    
                except Exception as e:
                    logging.error(f"❌ Scraper {scraper} failed: {e}")
                    results['sources_processed'].append({
                        'scraper': scraper,
                        'status': 'failed',
                        'error': str(e)
                    })
                    results['errors'].append(f"{scraper}: {e}")
            
            # Integrate results
            integration_results = self._integrate_daily_results()
            results.update(integration_results)
            
            results['success'] = len(results['errors']) == 0
            logging.info(f"✅ Daily SOTA extraction completed: {results}")
            
        except Exception as e:
            logging.error(f"❌ Daily extraction failed: {e}")
            results['errors'].append(str(e))
            
        finally:
            # Return to original directory
            os.chdir("/Users/sugiv/vscode_home/pwc")
            
        return results
    
    def _run_scraper(self, scraper_name: str) -> dict:
        """Run a specific scraper and return results"""
        try:
            # Run the scraper using SOTA-extractor's CLI with conda environment
            cmd = [
                "conda", "run", "-n", "axcell", "python",
                "-m", "sota_extractor.commands.cli",
                "--scraper", scraper_name,
                "--output", f"../daily_sota_updates/{scraper_name}_{datetime.now().strftime('%Y%m%d')}.json"
            ]
            
            logging.info(f"Running command: {' '.join(cmd)}")
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=1800,  # 30 minutes timeout
                cwd="/Users/sugiv/vscode_home/pwc/sota-extractor"  # Use absolute path
            )
            
            if result.returncode == 0:
                # Count records in output file
                output_file = f"../daily_sota_updates/{scraper_name}_{datetime.now().strftime('%Y%m%d')}.json"
                records = self._count_records_in_file(output_file)
                
                logging.info(f"✅ {scraper_name}: {records} records")
                return {'records': records, 'status': 'success'}
            else:
                error_msg = result.stderr or result.stdout or "Unknown error"
                raise Exception(f"Scraper failed: {error_msg}")
                
        except subprocess.TimeoutExpired:
            raise Exception("Scraper timed out after 30 minutes")
        except Exception as e:
            raise Exception(f"Scraper execution failed: {e}")
    
    def _count_records_in_file(self, file_path: str) -> int:
        """Count SOTA records in a JSON file"""
        try:
            if not os.path.exists(file_path):
                return 0
                
            with open(file_path, 'r') as f:
                data = json.load(f)
                
            # Count based on SOTA-extractor format
            if isinstance(data, list):
                # Count total SOTA records across all tasks
                total_records = 0
                for task in data:
                    if 'datasets' in task:
                        for dataset in task['datasets']:
                            if 'sota' in dataset:
                                total_records += len(dataset['sota'])
                return total_records
            else:
                return 1 if data else 0
                
        except Exception as e:
            logging.warning(f"Could not count records in {file_path}: {e}")
            return 0
    
    def _integrate_daily_results(self) -> dict:
        """Integrate daily scraper results into unified database"""
        try:
            logging.info("🔄 Integrating daily results")
            
            # Run the unified integration script
            cmd = [
                "conda", "run", "-n", "axcell", "python",
                "daily_integration_pipeline.py",
                "--date", datetime.now().strftime('%Y-%m-%d')
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=600  # 10 minutes timeout
            )
            
            if result.returncode == 0:
                logging.info("✅ Daily integration completed")
                return {'integration_status': 'success'}
            else:
                error_msg = result.stderr or result.stdout or "Integration failed"
                logging.error(f"❌ Integration failed: {error_msg}")
                return {'integration_status': 'failed', 'integration_error': error_msg}
                
        except Exception as e:
            logging.error(f"❌ Integration failed: {e}")
            return {'integration_status': 'failed', 'integration_error': str(e)}

def main():
    """Main execution function"""
    print("🤖 DAILY SOTA-EXTRACTOR AUTOMATION")
    print("=" * 50)
    print(f"📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    extractor = DailySOTAExtractor()
    results = extractor.run_daily_extraction()
    
    print(f"\n📊 DAILY SOTA EXTRACTION RESULTS")
    print("=" * 50)
    print(f"🕐 Timestamp: {results['timestamp']}")
    print(f"📈 Total Records: {results['records_found']}")
    print(f"✅ Success: {results['success']}")
    
    print(f"\n🔍 Sources Processed:")
    for source in results['sources_processed']:
        status_icon = "✅" if source['status'] == 'success' else "❌"
        if source['status'] == 'success':
            print(f"   {status_icon} {source['scraper']}: {source['records']} records")
        else:
            print(f"   {status_icon} {source['scraper']}: {source['error']}")
    
    if results['errors']:
        print(f"\n⚠️  Errors ({len(results['errors'])}):")
        for error in results['errors']:
            print(f"   - {error}")
    
    if results['success']:
        print(f"\n🎉 Daily SOTA extraction completed successfully!")
    else:
        print(f"\n⚠️  Daily extraction completed with errors")
        sys.exit(1)

if __name__ == "__main__":
    main()
