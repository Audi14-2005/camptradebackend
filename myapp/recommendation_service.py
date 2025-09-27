import numpy as np
import pandas as pd
import pickle
import os
from django.conf import settings
from supabase import create_client, Client
import math

# Lazy imports to reduce memory usage
def get_sklearn_imports():
    """Lazy import sklearn modules"""
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.linear_model import LogisticRegression
        from sklearn.metrics.pairwise import cosine_similarity
        return TfidfVectorizer, LogisticRegression, cosine_similarity
    except ImportError as e:
        print(f"Error importing sklearn: {e}")
        return None, None, None

class RecommendationService:
    def __init__(self):
        self.supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_ANON_KEY)
        self.model_loaded = False
        self.svd_model = None
        self.search_model = None
        self.user2idx = None
        self.item2idx = None
        self.idx2item = None
        self.items_map = None
        self.item_mean = None
        self.user_mean = None
        self.global_mean = None
        self.tfv = None
        self.clf = None
        self.itemid_to_row = None
        
    def load_data_from_supabase(self):
        """Load data from Supabase tables"""
        try:
            # Load items
            items_response = self.supabase.table('items').select('*').execute()
            self.items_df = pd.DataFrame(items_response.data)
            
            # Load ratings
            ratings_response = self.supabase.table('ratings').select('*').execute()
            self.ratings_df = pd.DataFrame(ratings_response.data)
            
            # Load searches
            searches_response = self.supabase.table('searches').select('*').execute()
            self.searches_df = pd.DataFrame(searches_response.data)
            
            print(f"Loaded {len(self.items_df)} items, {len(self.ratings_df)} ratings, {len(self.searches_df)} searches")
            return True
        except Exception as e:
            print(f"Error loading data from Supabase: {e}")
            return False
    
    def prepare_data(self):
        """Prepare data for model training"""
        try:
            # Create unique mappings for users and items
            unique_users = sorted(self.ratings_df['user_id'].unique().tolist())
            unique_items = sorted(self.items_df['item_id'].unique().tolist())
            
            self.user2idx = {u: i for i, u in enumerate(unique_users)}
            self.item2idx = {it: j for j, it in enumerate(unique_items)}
            self.idx2item = {j: it for it, j in self.item2idx.items()}
            
            self.n_users = len(self.user2idx)
            self.n_items = len(self.item2idx)
            
            # Add mapped indices to ratings
            self.ratings_df['uidx'] = self.ratings_df['user_id'].map(self.user2idx)
            self.ratings_df['iidx'] = self.ratings_df['item_id'].map(self.item2idx)
            
            # Drop rows where mapping failed
            self.ratings_df = self.ratings_df.dropna(subset=['uidx', 'iidx'])
            self.ratings_df['uidx'] = self.ratings_df['uidx'].astype(int)
            self.ratings_df['iidx'] = self.ratings_df['iidx'].astype(int)
            
            # Create items map
            self.items_map = self.items_df.set_index('item_id')['title'].to_dict()
            
            # Calculate mean ratings
            self.item_mean = self.ratings_df.groupby('item_id')['rating'].mean().to_dict()
            self.user_mean = self.ratings_df.groupby('user_id')['rating'].mean().to_dict()
            self.global_mean = self.ratings_df['rating'].mean()
            
            print(f"Data prepared: {self.n_users} users, {self.n_items} items")
            return True
        except Exception as e:
            print(f"Error preparing data: {e}")
            return False
    
    def train_svd_model(self):
        """Train FunkSVD model"""
        try:
            from .models import FunkSVD
            
            # Prepare interactions
            interactions = list(zip(
                self.ratings_df['uidx'].values,
                self.ratings_df['iidx'].values,
                self.ratings_df['rating'].values.astype(float)
            ))
            
            # Train model
            self.svd_model = FunkSVD(
                n_users=self.n_users,
                n_items=self.n_items,
                n_factors=40,
                lr=0.005,
                reg=0.02,
                n_epochs=12,
                seed=42
            )
            
            self.svd_model.fit(interactions)
            print("SVD model trained successfully")
            return True
        except Exception as e:
            print(f"Error training SVD model: {e}")
            return False
    
    def train_search_model(self):
        """Train search model"""
        try:
            # Lazy import sklearn modules
            TfidfVectorizer, LogisticRegression, cosine_similarity = get_sklearn_imports()
            if not all([TfidfVectorizer, LogisticRegression, cosine_similarity]):
                print("Sklearn modules not available")
                return False
            
            # Prepare TF-IDF on item titles
            item_titles = self.items_df['title'].fillna('').astype(str).tolist()
            self.tfv = TfidfVectorizer(max_features=5000, stop_words='english')
            self.tfv.fit(item_titles)
            item_title_vecs = self.tfv.transform(item_titles)
            
            # Mapping item_id -> row index in items DF
            self.itemid_to_row = {it: idx for idx, it in enumerate(self.items_df['item_id'].tolist())}
            
            # Build training pairs from searches
            neg_per_pos = 3
            rows = []
            unique_item_ids = self.items_df['item_id'].tolist()
            
            for _, r in self.searches_df.iterrows():
                q = r.get('search_query', '')
                u = r.get('user_id', None)
                clicked = r.get('clicked_item_id', None)
                
                if pd.isna(clicked) or clicked not in self.itemid_to_row:
                    continue
                
                # Positive example
                rows.append({'user_id': u, 'query': q, 'item_id': clicked, 'label': 1})
                
                # Negative examples
                negs = 0
                tries = 0
                while negs < neg_per_pos and tries < 50:
                    cand = np.random.choice(unique_item_ids)
                    if cand != clicked:
                        rows.append({'user_id': u, 'query': q, 'item_id': cand, 'label': 0})
                        negs += 1
                    tries += 1
            
            pairs_df = pd.DataFrame(rows)
            
            # Feature engineering
            pairs_df['qi_sim'] = pairs_df.apply(lambda r: self.compute_qi_sim(r['query'], r['item_id']), axis=1)
            pairs_df['item_mean_rating'] = pairs_df['item_id'].map(self.item_mean).fillna(self.global_mean)
            pairs_df['user_mean_rating'] = pairs_df['user_id'].map(self.user_mean).fillna(self.global_mean)
            
            # Train classifier
            X = pairs_df[['qi_sim', 'item_mean_rating', 'user_mean_rating']].fillna(0)
            y = pairs_df['label'].values
            
            self.clf = LogisticRegression(max_iter=1000)
            self.clf.fit(X, y)
            
            print("Search model trained successfully")
            return True
        except Exception as e:
            print(f"Error training search model: {e}")
            return False
    
    def compute_qi_sim(self, q_text, item_id):
        """Compute query-item similarity"""
        if (not isinstance(q_text, str)) or (item_id not in self.itemid_to_row):
            return 0.0
        try:
            # Lazy import cosine_similarity
            _, _, cosine_similarity = get_sklearn_imports()
            if cosine_similarity is None:
                return 0.0
                
            qv = self.tfv.transform([q_text])
            itv = self.tfv.transform([self.items_df.iloc[self.itemid_to_row[item_id]]['title']])
            return float(cosine_similarity(qv, itv)[0, 0])
        except:
            return 0.0
    
    def initialize_models(self):
        """Initialize and train all models"""
        if self.model_loaded:
            return True
            
        if not self.load_data_from_supabase():
            return False
            
        if not self.prepare_data():
            return False
            
        if not self.train_svd_model():
            return False
            
        if not self.train_search_model():
            return False
            
        self.model_loaded = True
        print("All models initialized successfully")
        return True
    
    def recommend(self, user_id, query=None, topk=10, alpha=0.6, candidate_pool=200):
        """Generate recommendations for a user"""
        if not self.model_loaded:
            if not self.initialize_models():
                return []
        
        # Fallback: unknown user -> return top popular items
        if user_id not in self.user2idx:
            pop = self.ratings_df.groupby('item_id')['rating'].mean().sort_values(ascending=False).index.tolist()
            return [{'item_id': it, 'title': self.items_map.get(it, ''), 'score': None} for it in pop[:topk]]
        
        uidx = self.user2idx[user_id]
        mf_scores = self.svd_model.user_scores(uidx)
        pool_idx = np.argsort(-mf_scores)[:candidate_pool]
        candidates = []
        
        for iidx in pool_idx:
            item_id = self.idx2item[iidx]
            mf_raw = float(mf_scores[iidx])
            mf_norm = (mf_raw - 1.0) / 4.0
            search_prob = 0.0
            
            if query:
                qi_sim = self.compute_qi_sim(query, item_id)
                item_m = self.item_mean.get(item_id, self.global_mean)
                user_m = self.user_mean.get(user_id, self.global_mean)
                
                Xfeat_df = pd.DataFrame(
                    [[qi_sim, item_m, user_m]],
                    columns=['qi_sim', 'item_mean_rating', 'user_mean_rating']
                )
                
                try:
                    search_prob = float(self.clf.predict_proba(Xfeat_df)[0, 1])
                except Exception:
                    search_prob = 0.0
            
            final_score = (alpha * mf_norm + (1.0 - alpha) * search_prob) if query else mf_norm
            
            candidates.append({
                'item_id': item_id,
                'title': self.items_map.get(item_id, ''),
                'mf_raw': mf_raw,
                'mf_norm': mf_norm,
                'search_prob': search_prob,
                'score': final_score
            })
        
        candidates = sorted(candidates, key=lambda x: x['score'], reverse=True)
        return candidates[:topk]

# Global instance
recommendation_service = RecommendationService()
