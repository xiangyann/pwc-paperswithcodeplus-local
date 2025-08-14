#!/usr/bin/env python3
"""
ArXiv OAI-PMH Bulk Harvester
============================

Uses ArXiv's official OAI-PMH protocol to bulk harvest metadata for:
- CS categories: cs.AI, cs.LG, cs.CV, cs.CL, cs.NE, cs.RO, cs.HC, cs.IR
- Related categories: stat.ML, eess.AS, eess.IV, eess.SP
- Focus areas: ML, AI, LLM, VLM, Agentic systems

Follows ArXiv's guidelines:
- Uses export.arxiv.org endpoint  
- Respects rate limits (4 req/sec with 1s sleep)
- Uses official OAI-PMH protocol
"""

import requests
import xml.etree.ElementTree as ET
import sqlite3
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import argparse
from urllib.parse import urlencode

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('oai_pmh_bulk_harvest.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class ArXivOAIHarvester:
    """Official OAI-PMH harvester for ArXiv metadata"""
    
    def __init__(self):
        # Use the official OAI-PMH endpoint (updated March 2025)
        self.oai_base_url = "https://oaipmh.arxiv.org/oai"
        self.db_path = "production_backfill_data/arxiv_oai_complete.db"
        
        # Rate limiting as recommended: 4 req/sec with 1s sleep
        self.rate_limit = 1.0
        
        # Target categories for CS, ML, AI, LLM, VLM, Agentic systems
        self.target_categories = [
            # Core CS/AI categories (correct OAI-PMH format)
            'cs:cs:AI',    # Artificial Intelligence
            'cs:cs:LG',    # Machine Learning  
            'cs:cs:CV',    # Computer Vision
            'cs:cs:CL',    # Computation and Language (NLP)
            'cs:cs:NE',    # Neural and Evolutionary Computing
            'cs:cs:RO',    # Robotics (Agentic systems)
            'cs:cs:HC',    # Human-Computer Interaction
            'cs:cs:IR',    # Information Retrieval
            'cs:cs:MA',    # Multiagent Systems (Agentic)
            'cs:cs:SD',    # Sound (for speech/audio models)
            
            # Statistics/ML
            'stat:stat:ML', # Machine Learning (Statistics)
            
            # Electrical Engineering (for signal/image processing)
            'eess:eess:AS', # Audio and Speech Processing
            'eess:eess:IV', # Image and Video Processing
            'eess:eess:SP', # Signal Processing
        ]
    
    def harvest_category_range(self, category: str, from_date: str = None, until_date: str = None) -> Dict:
        """
        Harvest all papers from a category using OAI-PMH ListRecords
        
        Args:
            category: ArXiv category (e.g. 'cs.AI')
            from_date: Start date YYYY-MM-DD (optional)
            until_date: End date YYYY-MM-DD (optional)
        """
        logger.info(f"🚀 Starting OAI-PMH harvest for category: {category}")
        
        results = {
            'category': category,
            'papers_harvested': 0,
            'papers_inserted': 0,
            'papers_updated': 0,
            'errors': []
        }
        
        try:
            conn = sqlite3.connect(self.db_path)
            
            # Build OAI-PMH ListRecords request
            params = {
                'verb': 'ListRecords',
                'metadataPrefix': 'arXiv',  # ArXiv-specific metadata format
                'set': category,            # Category filter
            }
            
            if from_date:
                params['from'] = from_date
            if until_date:
                params['until'] = until_date
            
            resumption_token = None
            
            while True:
                # Handle resumption token for pagination
                if resumption_token:
                    params = {
                        'verb': 'ListRecords',
                        'resumptionToken': resumption_token
                    }
                
                logger.info(f"🔄 Fetching batch for {category}...")
                
                # Make OAI-PMH request
                response = requests.get(self.oai_base_url, params=params, timeout=30)
                
                if response.status_code != 200:
                    logger.error(f"❌ HTTP {response.status_code} for {category}")
                    break
                
                # Parse OAI-PMH XML response
                try:
                    root = ET.fromstring(response.content)
                    
                    # Check for OAI-PMH errors
                    error_elem = root.find('.//{http://www.openarchives.org/OAI/2.0/}error')
                    if error_elem is not None:
                        error_msg = error_elem.text or "Unknown OAI error"
                        logger.error(f"❌ OAI-PMH error for {category}: {error_msg}")
                        break
                    
                    # Extract records
                    records = root.findall('.//{http://www.openarchives.org/OAI/2.0/}record')
                    
                    if not records:
                        logger.info(f"📄 No more records for {category}")
                        break
                    
                    logger.info(f"📊 Processing {len(records)} records for {category}")
                    
                    # Process each record
                    for record in records:
                        paper = self._parse_oai_record(record)
                        if paper and self._is_target_paper(paper):
                            if self._insert_or_update_paper(conn, paper):
                                results['papers_inserted'] += 1
                            else:
                                results['papers_updated'] += 1
                            results['papers_harvested'] += 1
                    
                    # Check for resumption token
                    resumption_elem = root.find('.//{http://www.openarchives.org/OAI/2.0/}resumptionToken')
                    if resumption_elem is not None and resumption_elem.text:
                        resumption_token = resumption_elem.text.strip()
                        logger.info(f"🔄 Continuing with resumption token for {category}")
                    else:
                        logger.info(f"✅ Completed harvesting {category}")
                        break
                    
                    # Rate limiting as recommended
                    time.sleep(self.rate_limit)
                    
                except ET.ParseError as e:
                    logger.error(f"❌ XML parse error for {category}: {e}")
                    break
            
            conn.close()
            
        except Exception as e:
            logger.error(f"❌ Category {category} failed: {e}")
            results['errors'].append(str(e))
        
        logger.info(f"✅ Category {category} complete: {results}")
        return results
    
    def _parse_oai_record(self, record) -> Optional[Dict]:
        """Parse OAI-PMH record into paper metadata"""
        try:
            # OAI-PMH namespaces
            oai_ns = '{http://www.openarchives.org/OAI/2.0/}'
            arxiv_ns = '{http://arxiv.org/OAI/arXiv/}'
            
            # Get record header info
            header = record.find(f'{oai_ns}header')
            if header is None:
                return None
                
            identifier = header.find(f'{oai_ns}identifier')
            datestamp = header.find(f'{oai_ns}datestamp')
            
            if identifier is None:
                return None
            
            # Get ArXiv metadata
            metadata = record.find(f'{oai_ns}metadata')
            if metadata is None:
                return None
                
            arxiv_elem = metadata.find(f'{arxiv_ns}arXiv')
            if arxiv_elem is None:
                return None
            
            # Extract fields
            id_elem = arxiv_elem.find(f'{arxiv_ns}id')
            title_elem = arxiv_elem.find(f'{arxiv_ns}title')
            abstract_elem = arxiv_elem.find(f'{arxiv_ns}abstract')
            categories_elem = arxiv_elem.find(f'{arxiv_ns}categories')
            
            # Extract authors
            authors = []
            authors_elem = arxiv_elem.find(f'{arxiv_ns}authors')
            if authors_elem is not None:
                author_elems = authors_elem.findall(f'{arxiv_ns}author')
                for author_elem in author_elems:
                    keyname = author_elem.find(f'{arxiv_ns}keyname')
                    forenames = author_elem.find(f'{arxiv_ns}forenames')
                    
                    if keyname is not None:
                        name = keyname.text or ""
                        if forenames is not None and forenames.text:
                            name = f"{forenames.text} {name}"
                        authors.append(name.strip())
            
            # Parse categories
            categories = []
            primary_category = None
            if categories_elem is not None and categories_elem.text:
                cats = categories_elem.text.strip().split()
                categories = cats
                primary_category = cats[0] if cats else None
            
            # Extract optional fields
            journal_ref = arxiv_elem.find(f'{arxiv_ns}journal-ref')
            doi = arxiv_elem.find(f'{arxiv_ns}doi')
            comments = arxiv_elem.find(f'{arxiv_ns}comments')
            
            paper = {
                'identifier': identifier.text if identifier is not None else None,
                'arxiv_id': id_elem.text if id_elem is not None else None,
                'title': title_elem.text.strip() if title_elem is not None and title_elem.text else None,
                'authors': '; '.join(authors) if authors else None,
                'categories': ' '.join(categories) if categories else None,
                'primary_category': primary_category,
                'abstract': abstract_elem.text.strip() if abstract_elem is not None and abstract_elem.text else None,
                'published_date': datestamp.text[:10] if datestamp is not None else None,
                'updated_date': datestamp.text[:10] if datestamp is not None else None,
                'doi': doi.text if doi is not None and doi.text else None,
                'journal_ref': journal_ref.text if journal_ref is not None and journal_ref.text else None,
                'comments': comments.text if comments is not None and comments.text else None
            }
            
            return paper
            
        except Exception as e:
            logger.error(f"❌ Failed to parse OAI record: {e}")
            return None
    
    def _is_target_paper(self, paper: Dict) -> bool:
        """Check if paper belongs to our target categories"""
        if not paper.get('primary_category'):
            return False
        
        # Convert OAI-PMH format (cs:cs:AI) to standard format (cs.AI) for comparison
        primary_cat = paper['primary_category']
        
        # OAI-PMH uses categories like 'cs.AI' in the metadata, not 'cs:cs:AI'
        # So we need to check against the standard format
        target_standard_formats = [
            'cs.AI', 'cs.LG', 'cs.CV', 'cs.CL', 'cs.NE', 'cs.RO', 'cs.HC', 
            'cs.IR', 'cs.MA', 'cs.SD', 'stat.ML', 'eess.AS', 'eess.IV', 'eess.SP'
        ]
        
        return primary_cat in target_standard_formats
    
    def _insert_or_update_paper(self, conn: sqlite3.Connection, paper: Dict) -> bool:
        """Insert or update paper in database"""
        try:
            cursor = conn.cursor()
            
            # Check if paper exists
            cursor.execute(
                "SELECT arxiv_id FROM oai_papers WHERE arxiv_id = ?",
                (paper['arxiv_id'],)
            )
            
            exists = cursor.fetchone()
            
            if exists:
                # Update existing paper
                cursor.execute('''
                    UPDATE oai_papers SET
                        title = ?, authors = ?, categories = ?, primary_category = ?,
                        abstract = ?, updated_date = ?, doi = ?, journal_ref = ?, comments = ?
                    WHERE arxiv_id = ?
                ''', (
                    paper['title'], paper['authors'], paper['categories'],
                    paper['primary_category'], paper['abstract'], paper['updated_date'],
                    paper['doi'], paper['journal_ref'], paper['comments'],
                    paper['arxiv_id']
                ))
                conn.commit()
                return False  # Updated, not inserted
            else:
                # Insert new paper
                cursor.execute('''
                    INSERT INTO oai_papers 
                    (identifier, arxiv_id, title, authors, categories, primary_category,
                     abstract, published_date, updated_date, doi, journal_ref, comments)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    paper['identifier'], paper['arxiv_id'], paper['title'],
                    paper['authors'], paper['categories'], paper['primary_category'],
                    paper['abstract'], paper['published_date'], paper['updated_date'],
                    paper['doi'], paper['journal_ref'], paper['comments']
                ))
                conn.commit()
                return True  # Inserted
                
        except Exception as e:
            logger.error(f"❌ Database error for {paper.get('arxiv_id', 'unknown')}: {e}")
            return False
    
    def harvest_all_target_categories(self, from_date: str = None, until_date: str = None) -> Dict:
        """Harvest all papers from target categories"""
        logger.info("🎯 Starting bulk harvest for all target categories")
        
        total_results = {
            'categories_processed': 0,
            'total_papers_harvested': 0,
            'total_papers_inserted': 0,
            'total_papers_updated': 0,
            'category_results': [],
            'errors': []
        }
        
        for category in self.target_categories:
            try:
                logger.info(f"📂 Processing category: {category}")
                
                result = self.harvest_category_range(category, from_date, until_date)
                
                total_results['categories_processed'] += 1
                total_results['total_papers_harvested'] += result['papers_harvested']
                total_results['total_papers_inserted'] += result['papers_inserted']
                total_results['total_papers_updated'] += result['papers_updated']
                total_results['category_results'].append(result)
                total_results['errors'].extend(result['errors'])
                
                # Brief pause between categories
                time.sleep(2)
                
            except Exception as e:
                logger.error(f"❌ Failed to process category {category}: {e}")
                total_results['errors'].append(f"{category}: {str(e)}")
        
        logger.info("🎉 Bulk harvest completed!")
        logger.info(f"📊 Categories processed: {total_results['categories_processed']}")
        logger.info(f"📄 Total papers harvested: {total_results['total_papers_harvested']}")
        logger.info(f"✅ Papers inserted: {total_results['total_papers_inserted']}")
        logger.info(f"🔄 Papers updated: {total_results['total_papers_updated']}")
        
        return total_results

def main():
    parser = argparse.ArgumentParser(description="ArXiv OAI-PMH Bulk Harvester")
    parser.add_argument('--category', type=str, help='Single category to harvest (e.g. cs.AI)')
    parser.add_argument('--from-date', type=str, help='Start date YYYY-MM-DD')
    parser.add_argument('--until-date', type=str, help='End date YYYY-MM-DD')
    parser.add_argument('--recent', type=int, help='Harvest last N days')
    
    args = parser.parse_args()
    
    harvester = ArXivOAIHarvester()
    
    # Calculate date range if --recent is specified
    from_date = args.from_date
    until_date = args.until_date
    
    if args.recent:
        until_date = datetime.now().strftime('%Y-%m-%d')
        from_date = (datetime.now() - timedelta(days=args.recent)).strftime('%Y-%m-%d')
        logger.info(f"📅 Harvesting recent {args.recent} days: {from_date} to {until_date}")
    
    if args.category:
        # Single category harvest
        result = harvester.harvest_category_range(args.category, from_date, until_date)
        print(f"\n🎯 HARVEST COMPLETE FOR {args.category}")
        print(f"📄 Papers harvested: {result['papers_harvested']}")
        print(f"✅ Papers inserted: {result['papers_inserted']}")
        print(f"🔄 Papers updated: {result['papers_updated']}")
    else:
        # All target categories
        results = harvester.harvest_all_target_categories(from_date, until_date)
        print(f"\n🎉 BULK HARVEST COMPLETE!")
        print(f"📂 Categories processed: {results['categories_processed']}")
        print(f"📄 Total papers harvested: {results['total_papers_harvested']}")
        print(f"✅ Total papers inserted: {results['total_papers_inserted']}")
        print(f"🔄 Total papers updated: {results['total_papers_updated']}")

if __name__ == "__main__":
    main()
