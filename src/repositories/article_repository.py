from src.database import daily_sun_db
from src.models.article import Article
from pymongo import UpdateOne
from bson.objectid import ObjectId
from datetime import datetime, timedelta, timezone

class ArticleRepository:
    @staticmethod
    def find_by_id(article_id):
        """Retrieve an article by its GraphQL ID or source slug."""
        if article_id is None:
            return None

        article_collection = daily_sun_db["news_articles"]
        id_candidates = [{"_id": article_id}]
        if isinstance(article_id, str):
            try:
                id_candidates.append({"_id": ObjectId(article_id)})
            except Exception:
                pass

        article = article_collection.find_one(
            {"$or": id_candidates + [{"slug": str(article_id)}]}
        )
        return Article.from_dict(article) if article else None

    @staticmethod
    def upsert(article):
        """
        Upsert an article into the 'news_articles' collection in MongoDB.
        """
        article_collection = daily_sun_db["news_articles"]
        article_dict = article.to_dict()
        # Remove _id from the update to avoid MongoDB error
        article_dict.pop("_id", None)
        
        article_collection.update_one(
            {"slug": article.slug},
            {"$set": article_dict},
            upsert=True
        )

    @staticmethod
    def bulk_upsert(articles):
        """
        Bulk upsert articles into the 'news_articles' collection based on slug.
        """
        if not articles:
            return

        article_collection = daily_sun_db["news_articles"]
        operations = []
        for article in articles:
            article_dict = article.to_dict()
            # Remove _id from the update to avoid MongoDB error
            article_dict.pop("_id", None)
            
            operations.append(
                UpdateOne(
                    {"slug": article.slug},
                    {"$set": article_dict},
                    upsert=True
                )
            )
        
        if operations:
            article_collection.bulk_write(operations)

    @staticmethod
    def find_recent(limit_days=3):
        """
        Retrieve articles from the last N days, sorted by published_at descending.
        """
        article_collection = daily_sun_db["news_articles"]
        # Calculate threshold as ISO 8601 string
        threshold = (datetime.now(timezone.utc) - timedelta(days=limit_days)).isoformat().replace('+00:00', 'Z')
        query = {"published_at": {"$gte": threshold}}
        articles = article_collection.find(query).sort("published_at", -1)
        return [Article.from_dict(article) for article in articles]

    @staticmethod
    def find_by_sports_type(sports_type, limit_days=3):
        """
        Retrieve articles by sports_type from the last N days, sorted by published_at descending.
        """
        return ArticleRepository.find_recent_filtered(sports_type=sports_type, limit_days=limit_days)

    @staticmethod
    def find_recent_filtered(sports_type=None, gender=None, limit_days=3):
        """
        Retrieve articles from the last N days, optionally narrowed by sports_type
        and gender, sorted by published_at descending.
        """
        article_collection = daily_sun_db["news_articles"]
        # Calculate threshold as ISO 8601 string
        threshold = (datetime.now(timezone.utc) - timedelta(days=limit_days)).isoformat().replace('+00:00', 'Z')
        query = {"published_at": {"$gte": threshold}}
        if sports_type:
            query["sports_type"] = sports_type
        if gender:
            query["gender"] = gender
        articles = article_collection.find(query).sort("published_at", -1)
        return [Article.from_dict(article) for article in articles]
    
    @staticmethod
    def delete_not_recent(limit_days=3):
        """
        Delete articles older than N days, sorted by published_at descending.
        """
        article_collection = daily_sun_db["news_articles"]
        # Calculate threshold as ISO 8601 string
        threshold = (datetime.now(timezone.utc) - timedelta(days=limit_days)).isoformat().replace('+00:00', 'Z')
        query = {"published_at": {"$lt": threshold}}
        article_collection.delete_many(query)
