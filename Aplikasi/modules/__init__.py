from ._scrape import scrape_article
from ._trends import get_trends_data
from ._db import create_or_update_article, update_seo, get_article_id_by_title, get_seo_by_article_id, get_seo_recommendations
from ._prompt import create_long_tail_prompt, create_title_prompt, create_meta_description_prompt, create_url_prompt 
from ._scrape_and_optimize import optimize

__all__ = ["scrape_article",
           "create_or_update_article",
           "get_trends_data",
           "create_long_tail_prompt",
           "create_title_prompt",
           "create_meta_description_prompt",
           "create_url_prompt",
           "get_seo_recommendations",
           "update_seo",
           "get_article_id_by_title",
           "get_seo_by_article_id",
           "optimize",]