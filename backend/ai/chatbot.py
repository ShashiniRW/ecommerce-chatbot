import os
from langchain_groq import ChatGroq
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from database import SessionLocal
from models import Order, Product
import re

class ChatbotService:
    def __init__(self):
        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            groq_api_key=os.getenv("GROQ_API_KEY"),
            temperature=0.3
        )
        
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/text-embedding-004",
            google_api_key=os.getenv("GEMINI_API_KEY")
        )
        
        self.qdrant_client = QdrantClient(url=os.getenv("QDRANT_URL", "http://localhost:6333"))
        self.collection_name = "products"
        self._init_vector_store()
    
    def _init_vector_store(self):
        try:
            # Check if collection exists
            collections = self.qdrant_client.get_collections().collections
            collection_exists = any(c.name == self.collection_name for c in collections)
            
            # Only sync if collection doesn't exist
            if not collection_exists:
                from qdrant_client.models import Distance, VectorParams
                self.qdrant_client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(size=768, distance=Distance.COSINE)
                )
                print("✅ Qdrant collection created")
                self._sync_products_to_qdrant()
            else:
                print("✅ Using existing Qdrant collection")
            
            # Initialize vector store
            self.vector_store = QdrantVectorStore(
                client=self.qdrant_client,
                collection_name=self.collection_name,
                embedding=self.embeddings
            )
            
        except Exception as e:
            print(f"Vector store initialization error: {e}")
    
    def _sync_products_to_qdrant(self):
        db = SessionLocal()
        try:
            products = db.query(Product).all()
            
            if not products:
                print("⚠️ No products found in PostgreSQL database!")
                return
            
            print(f"📦 Syncing {len(products)} products to Qdrant...")
            
            # Create enhanced text descriptions for better search
            texts = []
            metadatas = []
            
            for p in products:
                # Enhanced searchable text
                searchable_text = f"{p.name} {p.category} {p.description}"
                texts.append(searchable_text)
                
                metadatas.append({
                    "product_id": p.product_id,
                    "name": p.name,
                    "price": float(p.price),
                    "category": p.category,
                    "stock": p.stock,
                    "description": p.description
                })
            
            self.vector_store = QdrantVectorStore.from_texts(
                texts=texts,
                embedding=self.embeddings,
                metadatas=metadatas,
                collection_name=self.collection_name,
                url=os.getenv("QDRANT_URL")
            )
            
            print(f"✅ {len(products)} products synced to Qdrant successfully!")
            
        except Exception as e:
            print(f"Error syncing products: {e}")
        finally:
            db.close()
    
    def _detect_intent(self, message: str) -> str:
        message_lower = message.lower()
        
        # Updated regex to match order IDs (ORD followed by letters/numbers)
        if re.search(r'\bORD[A-Z0-9]+\b', message.upper()):
            return "order_status"
        
        if any(word in message_lower for word in ["track", "order status", "where is my order", "delivery"]):
            return "order_status"
        elif any(word in message_lower for word in ["return", "refund", "policy", "send back"]):
            return "return_policy"
        elif any(word in message_lower for word in ["recommend", "suggest", "looking for", "need", "want", "buy", "show me", "available", "product", "wireless", "keyboard", "mouse", "headphone"]):
            return "product_search"
        else:
            return "general"
    
    def _extract_order_id(self, message: str) -> str:
        # Updated pattern: ORD followed by at least 3 alphanumeric characters
        # This prevents matching just the word "order" in sentences
        pattern = r'\bORD[A-Z0-9]{3,}\b'
        match = re.search(pattern, message.upper())
        return match.group(0) if match else None
    
    async def _handle_order_status(self, message: str) -> str:
        order_id = self._extract_order_id(message)
        
        if not order_id:
            return "I'd be happy to help you track your order! Please provide your order ID (e.g., ORD001)."
        
        db = SessionLocal()
        try:
            order = db.query(Order).filter(Order.order_id == order_id).first()
            
            if not order:
                return f"I couldn't find order {order_id}. Please check your order ID and try again."
            
            return f"Order {order_id} status: {order.status.upper()}. Total amount: ${order.total_amount:.2f}. Ordered on: {order.created_at.strftime('%Y-%m-%d')}."
        finally:
            db.close()
    
    def _handle_return_policy(self) -> str:
        return ("Our return policy: You can return items within 30 days of delivery for a full refund. "
                "Items must be unused and in original packaging. To initiate a return, please contact "
                "our support team with your order number.")
    
    async def search_products(self, query: str, limit: int = 10):
        try:
            # Use similarity search with score to filter by relevance
            results_with_scores = self.vector_store.similarity_search_with_score(query, k=limit)
            
            # Filter by relevance threshold (lower score = more similar)
            # Adjust threshold based on your needs (0.0-1.0 range)
            RELEVANCE_THRESHOLD = 0.7
            filtered_results = [
                (doc, score) for doc, score in results_with_scores 
                if score < RELEVANCE_THRESHOLD
            ]
            
            # Deduplicate by product_id
            seen_ids = set()
            unique_results = []
            
            for doc, score in filtered_results:
                pid = doc.metadata.get('product_id')
                if pid and pid not in seen_ids:
                    seen_ids.add(pid)
                    unique_results.append({
                        "text": doc.page_content, 
                        "metadata": doc.metadata,
                        "relevance_score": score
                    })
            
            return unique_results
        except Exception as e:
            print(f"Product search error: {e}")
            return []
    
    async def _handle_product_search(self, message: str) -> str:
        products = await self.search_products(message, limit=15)
        
        if not products:
            return "I couldn't find any products matching your request. Could you provide more details about what you're looking for?"
        
        # Filter by category keywords for better results
        message_lower = message.lower()
        if "keyboard" in message_lower:
            products = [p for p in products if "keyboard" in p['metadata']['name'].lower()]
        elif "mouse" in message_lower:
            products = [p for p in products if "mouse" in p['metadata']['name'].lower()]
        elif "wireless" in message_lower:
            products = [p for p in products if "wireless" in p['metadata']['name'].lower()]
        elif "headphone" in message_lower or "earbuds" in message_lower:
            products = [p for p in products if any(word in p['metadata']['name'].lower() for word in ["headphone", "earbuds"])]
        
        if not products:
            return "I couldn't find any products matching your specific request. Here are some related products:\n\n" + await self._format_product_list(products[:3])
        
        # Limit to reasonable number
        max_products = min(len(products), 8)
        products = products[:max_products]
        
        return await self._format_product_list(products)
    
    async def _format_product_list(self, products: list) -> str:
        response = "Here are the products I found:\n\n"
        for i, product in enumerate(products, 1):
            metadata = product['metadata']
            response += f"{i}. **{metadata['name']}** - ${metadata['price']}\n"
            response += f"   {metadata.get('description', '')}\n"
            response += f"   📁 Category: {metadata.get('category', 'N/A')} | 📦 Stock: {metadata.get('stock', 'N/A')}\n\n"
        
        return response.strip()
    
    async def _handle_general(self, message: str, history: list) -> str:
        products = await self.search_products(message, limit=3)
        
        product_context = ""
        if products:
            product_context = "\n\nRelevant products in our store:\n"
            for p in products:
                meta = p['metadata']
                product_context += f"- {meta['name']}: ${meta['price']} ({meta.get('description', '')})\n"
        
        context = "\n".join([f"{msg['role']}: {msg['content']}" for msg in history[-10:]])
        
        prompt = f"""You are a helpful e-commerce customer support assistant.

IMPORTANT RULES:
1. ONLY mention products explicitly listed below
2. NEVER make up product names or brands
3. Keep responses concise (2-3 sentences)
4. If asked about products, suggest they ask specifically about what they're looking for
{product_context}

Previous conversation:
{context}

Customer: {message}

Provide a helpful, friendly response:"""
        
        response = self.llm.invoke(prompt)
        return response.content
    
    async def process_message(self, message: str, history: list = []):
        intent = self._detect_intent(message)
        
        if intent == "order_status":
            response = await self._handle_order_status(message)
        elif intent == "return_policy":
            response = self._handle_return_policy()
        elif intent == "product_search":
            response = await self._handle_product_search(message)
        else:
            response = await self._handle_general(message, history)
        
        return response, intent