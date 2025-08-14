#!/usr/bin/env python3
"""
🤖 SMART LLM-BASED PAPER CLASSIFICATION
Two-tier classification system:
1. Try to map to known SOTA categories
2. If not applicable, let LLM suggest specific subcategory
NO MORE GENERIC "Others"!
"""

import requests
import json
import sqlite3
import pandas as pd
from typing import List, Dict, Optional, Tuple
import time
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SmartDeepSeekClassifier:
    """Smart LLM-based classifier with dynamic category creation"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.deepseek.com/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        # Known SOTA categories (first priority)
        self.known_categories = [
            "Reinforcement Learning",
            "Image Classification", 
            "Object Detection",
            "Semantic Segmentation",
            "Question Answering",
            "Speech Recognition",
            "Machine Translation",
            "Sentiment Analysis",
            "Language Modeling",
            "Named Entity Recognition",
            "Computer Vision",
            "Natural Language Processing",
            "Deep Learning",
            "Machine Learning"
        ]
        
    def create_smart_classification_prompt(self, title: str, abstract: str) -> str:
        """Create smart two-tier classification prompt"""
        known_str = ", ".join(self.known_categories)
        
        prompt = f"""You are an expert AI/ML research paper classifier. 

Paper Details:
Title: {title}
Abstract: {abstract}

CLASSIFICATION INSTRUCTIONS:

1. FIRST, check if this paper fits ANY of these established categories:
   {known_str}

2. If it fits one of these categories perfectly, respond with EXACTLY that category name.

3. If it DOESN'T fit any of these categories well, suggest a SPECIFIC, DESCRIPTIVE category that captures what this paper is actually about.

Examples of good specific categories:
- "Quantum Computing"
- "Robotics"
- "Biomedical Imaging" 
- "Time Series Analysis"
- "Graph Neural Networks"
- "Federated Learning"
- "Adversarial Attacks"
- "Multimodal Learning"

AVOID generic terms like "Others", "General", "Various", "Mixed"

Respond with ONLY the category name, nothing else.

Category:"""
        
        return prompt
    
    def classify_paper_smart(self, title: str, abstract: str, max_retries: int = 3) -> Tuple[Optional[str], str]:
        """
        Smart classification returning (category, type)
        type is either 'known' or 'dynamic'
        """
        if not title or not abstract:
            return "Unclassified", "dynamic"
            
        prompt = self.create_smart_classification_prompt(title, abstract)
        
        payload = {
            "model": "deepseek-chat",
            "messages": [
                {
                    "role": "user", 
                    "content": prompt
                }
            ],
            "temperature": 0.2,  # Slightly higher for creativity in dynamic categories
            "max_tokens": 100,   # Allow longer category names
            "top_p": 0.95
        }
        
        for attempt in range(max_retries):
            try:
                response = requests.post(
                    self.base_url,
                    headers=self.headers,
                    json=payload,
                    timeout=30
                )
                
                if response.status_code == 200:
                    result = response.json()
                    classification = result['choices'][0]['message']['content'].strip()
                    
                    # Remove any quotes or extra text
                    classification = classification.replace('"', '').replace("'", "")
                    if ':' in classification:
                        classification = classification.split(':')[-1].strip()
                    
                    # Check if it's a known category
                    if classification in self.known_categories:
                        return classification, "known"
                    
                    # Check for partial matches with known categories
                    for known_cat in self.known_categories:
                        if (known_cat.lower() in classification.lower() or 
                            classification.lower() in known_cat.lower()):
                            return known_cat, "known"
                    
                    # It's a dynamic category
                    return classification, "dynamic"
                        
                else:
                    logger.warning(f"API error {response.status_code}: {response.text}")
                    if attempt < max_retries - 1:
                        time.sleep(2 ** attempt)
                        
            except Exception as e:
                logger.error(f"Classification error (attempt {attempt + 1}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)
                    
        logger.error(f"Failed to classify paper after {max_retries} attempts")
        return "Unclassified", "dynamic"
    
    def classify_batch_smart(self, papers: List[Dict], batch_size: int = 100) -> List[Dict]:
        """Smart batch classification with category tracking"""
        results = []
        total = len(papers)
        
        # Category counters
        known_count = 0
        dynamic_count = 0
        category_distribution = {}
        
        logger.info(f"🤖 Starting SMART LLM classification of {total} papers")
        logger.info(f"📊 Will track both KNOWN and DYNAMIC categories")
        
        for i, paper in enumerate(papers, 1):
            try:
                classification, cat_type = self.classify_paper_smart(
                    paper.get('title', ''),
                    paper.get('abstract', '')
                )
                
                result = paper.copy()
                result['llm_classification'] = classification
                result['category_type'] = cat_type
                result['classified_at'] = datetime.now().isoformat()
                results.append(result)
                
                # Update counters
                if cat_type == 'known':
                    known_count += 1
                else:
                    dynamic_count += 1
                
                if classification in category_distribution:
                    category_distribution[classification] += 1
                else:
                    category_distribution[classification] = 1
                
                # Progress reporting with category type
                if i % 10 == 0:
                    logger.info(f"📊 Progress: {i}/{total} ({i/total*100:.1f}%) - Last: {classification} ({cat_type})")
                    logger.info(f"   📈 Known: {known_count}, Dynamic: {dynamic_count}")
                
                # Rate limiting
                time.sleep(0.5)  # 2 requests per second
                
                # Batch processing checkpoint
                if i % batch_size == 0:
                    logger.info(f"💾 Checkpoint: Processed {i} papers")
                    logger.info(f"   🎯 Top categories so far:")
                    sorted_cats = sorted(category_distribution.items(), key=lambda x: x[1], reverse=True)
                    for cat, count in sorted_cats[:5]:
                        logger.info(f"     {cat}: {count}")
                    
            except Exception as e:
                logger.error(f"Error processing paper {i}: {e}")
                result = paper.copy()
                result['llm_classification'] = 'Unclassified'
                result['category_type'] = 'dynamic'
                result['classified_at'] = datetime.now().isoformat()
                results.append(result)
                dynamic_count += 1
        
        logger.info(f"✅ Completed SMART LLM classification of {total} papers")
        logger.info(f"📊 Final Results:")
        logger.info(f"   🎯 Known SOTA categories: {known_count}")
        logger.info(f"   🆕 Dynamic categories: {dynamic_count}")
        logger.info(f"   📈 Total unique categories: {len(category_distribution)}")
        
        logger.info(f"\n📋 COMPLETE CATEGORY DISTRIBUTION:")
        sorted_cats = sorted(category_distribution.items(), key=lambda x: x[1], reverse=True)
        for cat, count in sorted_cats:
            cat_type = "KNOWN" if cat in self.known_categories else "DYNAMIC"
            logger.info(f"   {cat:<30} {count:>4} ({cat_type})")
        
        return results

def classify_production_papers_smart(api_key: str, limit: int = 500):
    """Smart classification of production papers"""
    logger.info("🚀 STARTING SMART LLM-BASED PAPER CLASSIFICATION")
    logger.info("🎯 No more generic 'Others' - creating rich taxonomy!")
    
    # Initialize smart classifier
    classifier = SmartDeepSeekClassifier(api_key)
    
    # Connect to database
    conn = sqlite3.connect('production_pipeline/pwc_production.db')
    
    # Get unclassified papers
    query = """
    SELECT p.arxiv_id, p.title, p.abstract, p.categories as arxiv_categories
    FROM papers p
    LEFT JOIN sota_records s ON p.arxiv_id = s.paper_id
    WHERE p.title IS NOT NULL 
    AND p.abstract IS NOT NULL
    AND (s.task IS NULL OR s.task = 'Unknown')
    LIMIT ?
    """
    
    papers_df = pd.read_sql_query(query, conn, params=[limit])
    logger.info(f"📚 Found {len(papers_df)} papers to classify")
    
    # Convert to list of dicts for processing
    papers = papers_df.to_dict('records')
    
    # Smart classification
    classified_papers = classifier.classify_batch_smart(papers)
    
    # Update database with smart classifications
    logger.info("💾 Updating database with SMART classifications")
    
    update_count = 0
    for paper in classified_papers:
        try:
            cursor = conn.cursor()
            
            # Check if SOTA record exists
            cursor.execute("""
                SELECT id FROM sota_records 
                WHERE paper_id = ? AND task IS NOT NULL
            """, (paper['arxiv_id'],))
            
            existing = cursor.fetchone()
            
            # Set confidence based on category type
            confidence = 0.9 if paper['category_type'] == 'known' else 0.8
            
            if existing:
                # Update existing record
                cursor.execute("""
                    UPDATE sota_records 
                    SET task = ?, source = 'deepseek_llm_smart', confidence = ?
                    WHERE paper_id = ? AND (task IS NULL OR task = 'Unknown')
                """, (paper['llm_classification'], confidence, paper['arxiv_id']))
            else:
                # Insert new SOTA record
                cursor.execute("""
                    INSERT INTO sota_records (paper_id, task, source, confidence)
                    VALUES (?, ?, 'deepseek_llm_smart', ?)
                """, (paper['arxiv_id'], paper['llm_classification'], confidence))
            
            update_count += 1
            
        except Exception as e:
            logger.error(f"Database update error for {paper['arxiv_id']}: {e}")
    
    conn.commit()
    conn.close()
    
    # Final smart classification summary
    classifications = [p['llm_classification'] for p in classified_papers]
    category_types = [p['category_type'] for p in classified_papers]
    classification_counts = pd.Series(classifications).value_counts()
    
    known_categories = [c for c, t in zip(classifications, category_types) if t == 'known']
    dynamic_categories = [c for c, t in zip(classifications, category_types) if t == 'dynamic']
    
    logger.info(f"🎉 SMART CLASSIFICATION COMPLETE!")
    logger.info(f"📊 Updated {update_count} records")
    logger.info(f"🎯 Known SOTA categories: {len(known_categories)}")
    logger.info(f"🆕 Dynamic categories discovered: {len(set(dynamic_categories))}")
    
    logger.info(f"\n📈 ALL CATEGORIES (for Elasticsearch indexing):")
    for category, count in classification_counts.items():
        cat_type = "KNOWN" if category in classifier.known_categories else "DYNAMIC"
        logger.info(f"   {category:<30} {count:>6} ({cat_type})")
    
    return classified_papers

if __name__ == "__main__":
    # DeepSeek API key
    API_KEY = os.getenv("DEEPSEEK_API_KEY")
    if not API_KEY:
        raise ValueError("DEEPSEEK_API_KEY environment variable is required")
    
    print("🤖 SMART LLM-BASED PAPER CLASSIFICATION PIPELINE")
    print("="*60)
    print("🎯 No more generic 'Others' - creating rich taxonomy!")
    print("📊 Two-tier system: Known SOTA + Dynamic categories")
    print("🔍 Perfect for Elasticsearch indexing and UI discovery")
    print()
    
    # Run smart classification
    classified_papers = classify_production_papers_smart(API_KEY, limit=500)
    
    print(f"\n🎉 SUCCESS!")
    print(f"✅ Smart classification of {len(classified_papers)} papers")
    print(f"✅ Rich category taxonomy created")
    print(f"✅ Ready for Elasticsearch indexing")
    print(f"✅ No more generic 'Others'!")
