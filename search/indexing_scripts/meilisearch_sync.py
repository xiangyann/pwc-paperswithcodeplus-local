#!/usr/bin/env python3
"""
PWC MeiliSearch Integration & Incremental Indexing System
Syncs data from SQLite database to DigitalOcean MeiliSearch
Supports incremental updates as Phase 2 & 3 continue processing
"""

import sqlite3
import json
import requests
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import argparse
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class PWCMeiliSearchSync:
    def __init__(self, 
                 db_path: str = "/Users/sugiv/vscode_home/pwc/production_backfill_data/arxiv_oai_complete.db",
                 meili_endpoint: str = "http://159.203.83.193:7700",
                 master_key: str = "gbqmdIQG4PhscJXhl2QbcfbTslbm+knl9m/tuLXTK3Y="):
        
        self.db_path = db_path
        self.meili_endpoint = meili_endpoint
        self.headers = {
            "Authorization": f"Bearer {master_key}",
            "Content-Type": "application/json"
        }
        
        # Index names for different data types
        self.indexes = {
            'papers': 'pwc_papers',
            'classifications': 'pwc_classifications', 
            'tesseract': 'pwc_tesseract_extractions',
            'external_sota': 'pwc_external_sota'
        }
        
        logger.info(f"🔍 MeiliSearch Sync initialized")
        logger.info(f"📊 Database: {db_path}")
        logger.info(f"🌐 MeiliSearch: {meili_endpoint}")
        
    def test_connection(self) -> bool:
        """Test MeiliSearch connection"""
        try:
            response = requests.get(f"{self.meili_endpoint}/health", headers=self.headers, timeout=10)
            if response.status_code == 200:
                logger.info("✅ MeiliSearch connection successful")
                return True
            else:
                logger.error(f"❌ MeiliSearch health check failed: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"❌ MeiliSearch connection failed: {e}")
            return False
    
    def setup_indexes(self):
        """Create and configure MeiliSearch indexes"""
        logger.info("🏗️ Setting up MeiliSearch indexes...")
        
        index_configs = {
            'pwc_papers': {
                'primaryKey': 'meili_id',
                'searchableAttributes': ['title', 'abstract', 'authors', 'categories'],
                'filterableAttributes': ['primary_category', 'published_date', 'categories'],
                'sortableAttributes': ['published_date', 'title'],
                'displayedAttributes': ['arxiv_id', 'title', 'abstract', 'authors', 'primary_category', 'published_date']
            },
            'pwc_classifications': {
                'primaryKey': 'meili_id', 
                'searchableAttributes': ['title', 'classification_type'],
                'filterableAttributes': ['classification_type', 'confidence_score', 'category'],
                'sortableAttributes': ['confidence_score', 'classified_date'],
                'displayedAttributes': ['arxiv_id', 'title', 'classification_type', 'confidence_score', 'category']
            },
            'pwc_tesseract_extractions': {
                'primaryKey': 'meili_id',
                'searchableAttributes': ['title', 'extracted_sota'],
                'filterableAttributes': ['extraction_status', 'category'],
                'sortableAttributes': ['extraction_date', 'processing_time'],
                'displayedAttributes': ['arxiv_id', 'title', 'extracted_sota', 'extraction_status', 'category']
            },
            'pwc_external_sota': {
                'primaryKey': 'id',
                'searchableAttributes': ['task_name', 'dataset_name', 'model_name', 'paper_title'],
                'filterableAttributes': ['source', 'metric_name', 'extracted_date'],
                'sortableAttributes': ['metric_value', 'extracted_date'],
                'displayedAttributes': ['source', 'task_name', 'dataset_name', 'model_name', 'metric_name', 'metric_value']
            }
        }
        
        for index_name, config in index_configs.items():
            try:
                # Create index
                create_payload = {"uid": index_name, "primaryKey": config['primaryKey']}
                response = requests.post(f"{self.meili_endpoint}/indexes", 
                                       json=create_payload, headers=self.headers)
                
                if response.status_code in [200, 202]:
                    logger.info(f"✅ Created index: {index_name}")
                elif response.status_code == 400:
                    logger.info(f"ℹ️  Index {index_name} already exists")
                else:
                    logger.error(f"❌ Failed to create {index_name}: {response.text}")
                    continue
                
                # Configure index settings
                settings_url = f"{self.meili_endpoint}/indexes/{index_name}/settings"
                settings = {k: v for k, v in config.items() if k != 'primaryKey'}
                
                response = requests.patch(settings_url, json=settings, headers=self.headers)
                if response.status_code == 202:
                    logger.info(f"✅ Configured settings for {index_name}")
                else:
                    logger.warning(f"⚠️  Failed to configure {index_name}: {response.text}")
                    
            except Exception as e:
                logger.error(f"❌ Error setting up {index_name}: {e}")
    
    def get_papers_data(self, limit: Optional[int] = None, last_sync_time: Optional[str] = None) -> List[Dict]:
        """Fetch papers data from database"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row  # Enable column access by name
            
            query = """
                SELECT arxiv_id, title, abstract, authors, primary_category, 
                       categories, published_date, updated_date
                FROM oai_papers 
                WHERE arxiv_id IS NOT NULL
            """
            
            params = []
            if last_sync_time:
                query += " AND updated_date > ?"
                params.append(last_sync_time)
                
            if limit:
                query += " LIMIT ?"
                params.append(limit)
            
            cursor = conn.execute(query, params)
            papers = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            logger.info(f"📄 Fetched {len(papers)} papers from database")
            return papers
            
        except Exception as e:
            logger.error(f"❌ Error fetching papers: {e}")
            return []
    
    def get_classifications_data(self, limit: Optional[int] = None, last_sync_time: Optional[str] = None) -> List[Dict]:
        """Fetch classification data from database"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            
            query = """
                SELECT pc.arxiv_id, p.title, p.primary_category, pc.classification_type,
                       pc.confidence_score, pc.classified_date
                FROM paper_classifications pc
                JOIN oai_papers p ON pc.arxiv_id = p.arxiv_id
                WHERE pc.arxiv_id IS NOT NULL
            """
            
            params = []
            if last_sync_time:
                query += " AND pc.classified_date > ?"
                params.append(last_sync_time)
                
            if limit:
                query += " LIMIT ?"
                params.append(limit)
            
            cursor = conn.execute(query, params)
            classifications = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            logger.info(f"🤖 Fetched {len(classifications)} classifications from database")
            return classifications
            
        except Exception as e:
            logger.error(f"❌ Error fetching classifications: {e}")
            return []
    
    def get_tesseract_data(self, limit: Optional[int] = None, last_sync_time: Optional[str] = None) -> List[Dict]:
        """Fetch Tesseract extraction data from database"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            
            query = """
                SELECT t.arxiv_id, t.title, t.category, t.extracted_sota,
                       t.extraction_status, t.extraction_date, t.processing_time
                FROM tesseract_sota_extractions t
                WHERE t.arxiv_id IS NOT NULL
            """
            
            params = []
            if last_sync_time:
                query += " AND t.extraction_date > ?"
                params.append(last_sync_time)
                
            if limit:
                query += " LIMIT ?"
                params.append(limit)
            
            cursor = conn.execute(query, params)
            extractions = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            logger.info(f"📊 Fetched {len(extractions)} Tesseract extractions from database")
            return extractions
            
        except Exception as e:
            logger.error(f"❌ Error fetching Tesseract data: {e}")
            return []
    
    def get_external_sota_data(self, limit: Optional[int] = None, last_sync_time: Optional[str] = None) -> List[Dict]:
        """Fetch external SOTA data from database"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            
            query = """
                SELECT id, source, task_name, dataset_name, model_name,
                       metric_name, metric_value, paper_title, arxiv_id,
                       extracted_date, raw_data
                FROM external_sota_records
                WHERE id IS NOT NULL
            """
            
            params = []
            if last_sync_time:
                query += " AND extracted_date > ?"
                params.append(last_sync_time)
                
            if limit:
                query += " LIMIT ?"
                params.append(limit)
            
            cursor = conn.execute(query, params)
            external_data = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            logger.info(f"🌐 Fetched {len(external_data)} external SOTA records from database")
            return external_data
            
        except Exception as e:
            logger.error(f"❌ Error fetching external SOTA data: {e}")
            return []
    
    def sync_to_meilisearch(self, index_name: str, documents: List[Dict], batch_size: int = 1000):
        """Sync documents to MeiliSearch in batches"""
        if not documents:
            logger.info(f"ℹ️  No documents to sync for {index_name}")
            return
            
        logger.info(f"🔄 Syncing {len(documents)} documents to {index_name}")
        
        # Fix document IDs - replace dots with underscores for MeiliSearch compatibility
        for doc in documents:
            if 'arxiv_id' in doc and doc['arxiv_id']:
                # Keep original arxiv_id for reference, create meili_id for indexing
                doc['meili_id'] = doc['arxiv_id'].replace('.', '_').replace('/', '_')
        
        # Process in batches
        for i in range(0, len(documents), batch_size):
            batch = documents[i:i + batch_size]
            
            try:
                response = requests.post(
                    f"{self.meili_endpoint}/indexes/{index_name}/documents",
                    json=batch,
                    headers=self.headers,
                    timeout=60
                )
                
                if response.status_code == 202:
                    task_id = response.json().get('taskUid')
                    logger.info(f"✅ Batch {i//batch_size + 1} synced (Task: {task_id})")
                else:
                    logger.error(f"❌ Sync failed for batch {i//batch_size + 1}: {response.text}")
                    
            except Exception as e:
                logger.error(f"❌ Error syncing batch {i//batch_size + 1}: {e}")
    
    def full_sync(self):
        """Perform full synchronization of all data"""
        logger.info("🔄 Starting full synchronization...")
        
        if not self.test_connection():
            logger.error("❌ Cannot connect to MeiliSearch, aborting sync")
            return
        
        self.setup_indexes()
        
        # Sync papers
        papers = self.get_papers_data()
        self.sync_to_meilisearch('pwc_papers', papers)
        
        # Sync classifications (if any exist)
        classifications = self.get_classifications_data()
        if classifications:
            self.sync_to_meilisearch('pwc_classifications', classifications)
        
        # Sync Tesseract extractions (if any exist) 
        tesseract_data = self.get_tesseract_data()
        if tesseract_data:
            self.sync_to_meilisearch('pwc_tesseract_extractions', tesseract_data)
        
        # Sync external SOTA
        external_data = self.get_external_sota_data()
        if external_data:
            self.sync_to_meilisearch('pwc_external_sota', external_data)
        
        # Record sync time
        sync_time = datetime.now().isoformat()
        with open('/tmp/last_meili_sync.txt', 'w') as f:
            f.write(sync_time)
        
        logger.info("✅ Full synchronization complete!")
    
    def incremental_sync(self):
        """Perform incremental synchronization of new/updated data"""
        logger.info("🔄 Starting incremental synchronization...")
        
        if not self.test_connection():
            logger.error("❌ Cannot connect to MeiliSearch, aborting sync")
            return
        
        # Get last sync time
        last_sync_time = None
        try:
            with open('/tmp/last_meili_sync.txt', 'r') as f:
                last_sync_time = f.read().strip()
                logger.info(f"📅 Last sync: {last_sync_time}")
        except FileNotFoundError:
            logger.info("📅 No previous sync found, performing initial sync")
            self.full_sync()
            return
        
        # Sync new classifications (Phase 2 ongoing)
        classifications = self.get_classifications_data(last_sync_time=last_sync_time)
        if classifications:
            self.sync_to_meilisearch('pwc_classifications', classifications)
        
        # Sync new Tesseract extractions (Phase 3 ongoing)
        tesseract_data = self.get_tesseract_data(last_sync_time=last_sync_time)
        if tesseract_data:
            self.sync_to_meilisearch('pwc_tesseract_extractions', tesseract_data)
        
        # Update sync time
        sync_time = datetime.now().isoformat()
        with open('/tmp/last_meili_sync.txt', 'w') as f:
            f.write(sync_time)
        
        logger.info("✅ Incremental synchronization complete!")
    
    def get_search_stats(self) -> Dict[str, Any]:
        """Get MeiliSearch index statistics"""
        stats = {}
        
        for index_type, index_name in self.indexes.items():
            try:
                response = requests.get(f"{self.meili_endpoint}/indexes/{index_name}/stats", 
                                      headers=self.headers)
                if response.status_code == 200:
                    stats[index_type] = response.json()
                else:
                    stats[index_type] = {'error': f'Status {response.status_code}'}
            except Exception as e:
                stats[index_type] = {'error': str(e)}
        
        return stats

def main():
    parser = argparse.ArgumentParser(description='PWC MeiliSearch Synchronization')
    parser.add_argument('--mode', choices=['full', 'incremental', 'stats', 'test'], 
                       required=True, help='Synchronization mode')
    
    args = parser.parse_args()
    
    sync = PWCMeiliSearchSync()
    
    if args.mode == 'test':
        success = sync.test_connection()
        exit(0 if success else 1)
    elif args.mode == 'full':
        sync.full_sync()
    elif args.mode == 'incremental':
        sync.incremental_sync() 
    elif args.mode == 'stats':
        stats = sync.get_search_stats()
        print(json.dumps(stats, indent=2))

if __name__ == "__main__":
    main()
