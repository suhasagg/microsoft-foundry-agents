from pydantic_settings import BaseSettings,SettingsConfigDict
class Settings(BaseSettings):
 model_config=SettingsConfigDict(env_file=".env",extra="ignore")
 foundry_project_endpoint:str="";foundry_model_name:str="";foundry_toolbox_mcp_endpoint:str=""
 database_url:str="";redis_url:str="";applicationinsights_connection_string:str=""
 azure_search_endpoint:str="";azure_search_index:str="";memory_store_id:str=""
