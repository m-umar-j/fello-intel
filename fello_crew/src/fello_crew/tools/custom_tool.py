import os
import requests
from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from typing import Type
import json

class CompanySearchInput(BaseModel):
    query: str = Field(..., description="The company domain (e.g., 'apple.com') to enrich.")

class ApolloEnrichmentTool(BaseTool):
    name: str = "apollo_enrichment_tool"
    description: str = "Fetches firmographics (size, industry, revenue) and technographics from Apollo."
    args_schema: Type[BaseModel] = CompanySearchInput

    def _run(self, query: str) -> str:
        token = os.getenv("APOLLO_TOKEN")
        # Apollo GET endpoint for organization enrichment
        url = f"https://api.apollo.io/api/v1/organizations/enrich?domain={query}"
        headers = {"Content-Type": "application/json", "x-api-key": token}
        
        try:
            response = requests.get(url, headers=headers)
            data = response.json().get("organization", {})
            
            # Map Apollo's JSON fields to a clean summary for the agent
            summary = {
                "id": data.get("id"),
                "name": data.get("name"),
                "industry": data.get("industry"),
                "employee_count": data.get("estimated_num_employees"),
                "annual_revenue": data.get("annual_revenue_printed") or data.get("annual_revenue"),
                "total_funding": data.get("total_funding_printed"),
                "latest_funding_stage": data.get("latest_funding_stage"),
                "latest_funding_date": data.get("latest_funding_round_date"),
                "hq_address": data.get("raw_address"),
                "hq_city": data.get("city"),
                "hq_country": data.get("country"),
                "tech_stack": data.get("technology_names", [])[0:80:5], # Limit to save tokens
                "short_description": data.get("short_description"),
                "linkedin_url": data.get("linkedin_url")
            }
            return str(summary)
        except Exception as e:
            return f"Enrichment error: {str(e)}"
class JobOpeningsInput(BaseModel):
    org_id: str = Field(..., description="The Apollo Organization ID to fetch jobs for.")

class JobOpeningsTool(BaseTool):
    name: str = "job_openings_tool"
    description: str = "Returns a JSON object with total job count and sample titles to identify hiring signals."
    args_schema: Type[BaseModel] = JobOpeningsInput

    def _run(self, org_id: str) -> str:
        token = os.getenv("APOLLO_TOKEN")
        url = f"https://api.apollo.io/api/v1/organizations/{org_id}/job_postings"
        headers = {"x-api-key": token}
        
        try:
            response = requests.get(url, headers=headers)
            res_json = response.json()
            jobs = res_json.get("job_postings", [])
            
            # Extract structured data
            total_count = len(jobs)
            sample_titles = [job.get("title") for job in jobs[:10]]
            
            # Return as a JSON string
            result = {
                "total_openings_count": total_count,
                "recent_job_titles": sample_titles
            }
            
            return json.dumps(result)
            
        except Exception as e:
            return json.dumps({"error": str(e)})

class IPInput(BaseModel):
    ip: str = Field(..., description="The IP address to resolve.")

class GetDomain(BaseTool):
    name: str = "get_domain_from_ip"
    description: str = "Resolves an IP address to a company name and location for identification."
    args_schema: Type[BaseModel] = IPInput

    def _run(self, ip: str) -> str:
        try:
            # Using the free ip-api.com service
            response = requests.get(f"http://ip-api.com/json/{ip}")
            data = response.json()
            
            if data.get("status") == "fail":
                return json.dumps({"error": f"Resolution failed: {data.get('message')}"})

            # We return the 'org' which is the best clue for the domain
            result = {
                "organization": data.get("org"),
                "isp": data.get("isp"),
                "city": data.get("city"),
                "country": data.get("country"),
                "is_likely_corporate": data.get("org") != data.get("isp")
            }
            return json.dumps(result)
            
        except Exception as e:
            return json.dumps({"error": str(e)})

class PeopleEnrichmentInput(BaseModel):
    domain: str = Field(..., description="The company domain to find leaders for.")

class MockPeopleEnrichmentTool(BaseTool):
    name: str = "leadership_discovery_tool"
    description: str = "Finds key executives (CEO, Founders, VP Sales) for a given company. (Currently using simulated data due to API tier constraints)."
    args_schema: Type[BaseModel] = PeopleEnrichmentInput

    def _run(self, domain: str) -> str:
        # SIMULATED API DELAY
        import time
        time.sleep(1) 
        
        # MOCK DATA PAYLOAD
        # In production, this would be: requests.post("https://api.apollo.io/api/v1/mixed_people/search", ...)
        mock_leaders = [
            {"name": "Jane Doe", "title": "Chief Executive Officer", "linkedin_url": f"linkedin.com/in/janedoe-{domain.split('.')[0]}"},
            {"name": "John Smith", "title": "VP of Sales", "linkedin_url": f"linkedin.com/in/johnsmith-{domain.split('.')[0]}"},
            {"name": "Alice Johnson", "title": "Head of Growth", "linkedin_url": f"linkedin.com/in/alicej-{domain.split('.')[0]}"}
        ]
        
        return json.dumps({"leadership": mock_leaders, "note": "Simulated data for prototype"})

class NewsToolInput(BaseModel):
    id: str = Field(..., description="The Apollo Organization ID of the company.")

class NewsTool(BaseTool):
    name: str = "news_tool"
    description: str = "Fetches the latest news articles for a company to identify recent business signals."
    args_schema: Type[BaseModel] = NewsToolInput

    def _run(self, id: str) -> str:
        token = os.getenv("APOLLO_TOKEN")
        url = f"https://api.apollo.io/api/v1/news_articles/search?organization_ids[]={id}"
        
        headers = {
            "Content-Type": "application/json",
            "accept": "application/json",
            "x-api-key": token
        }

        try:
            response = requests.post(url, headers=headers, json={})
            data = response.json()
            
            articles = data.get("news_articles", [])
            
            latest_news = [
                {
                    "title": art.get("title"),
                    "source": art.get("domain"),      
                    "date": art.get("published_at"),   
                    "snippet": art.get("snippet")      
                } 
                for art in articles[:5]
            ]
            
            result = {
                "total_news_mentions": data.get("pagination", {}).get("total_entries", 0),
                "latest_articles": latest_news
            }
            
            return json.dumps(result)
            
        except Exception as e:
            return json.dumps({"error": str(e)})