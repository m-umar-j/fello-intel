from crewai import Agent, Crew, Process, Task, LLM
from crewai.project import CrewBase, agent, crew, task
from typing import List

from fello_crew.models import AccountIntelligence
from fello_crew.tools.custom_tool import (
    ApolloEnrichmentTool, 
    GetDomain, 
    JobOpeningsTool, 
    NewsTool,
    MockPeopleEnrichmentTool
)

@CrewBase
class FelloAccountIntelligenceCrew:
    """Fello AI Account Intelligence & Enrichment Crew"""

    def __init__(self):
        self.mistral_llm = LLM(
            model="mistral/mistral-large-latest",
            temperature=0.3 # Slightly lower for more factual extraction
        )

    @agent
    def identifier_agent(self) -> Agent:
        return Agent(
            role="Account Identification Specialist",
            goal="Accurately identify the company name and domain from {input_data}",
            backstory=(
                "You are an expert at digital forensics and firmographics. "
                "Your job is to take raw signals like IP addresses or partial names "
                "and find the definitive corporate domain and entity name."
            ),
            tools=[GetDomain()],
            llm=self.mistral_llm,
            verbose=True
        )

    @agent
    def enrichment_agent(self) -> Agent:
        return Agent(
            role="Corporate Intelligence Researcher",
            goal="Gather deep firmographics, tech stacks, and hiring signals for {domain}",
            backstory=(
                "You are a master researcher with access to premium data APIs. "
                "You specialize in finding funding data, tech stacks, and business "
                "growth signals (hiring/news) that indicate sales opportunity."
            ),
            tools=[ApolloEnrichmentTool(), JobOpeningsTool(), NewsTool(), MockPeopleEnrichmentTool()],
            llm=self.mistral_llm,
            verbose=True
        )

    @agent
    def analyst_agent(self) -> Agent:
        return Agent(
            role="Senior Sales Strategist",
            goal="Synthesize signals into an intent score and actionable sales advice",
            backstory=(
                "You are a psychologist turned sales operations expert. You can look "
                "at website activity signals ({activity_signals}) and company data "
                "to determine exactly where a lead is in their buying journey."
            ),
            llm=self.mistral_llm,
            verbose=True
        )

    @task
    def identification_task(self) -> Task:
        return Task(
            description=(
                "Analyze the provided {input_data}. If it's an IP, use the GetDomain tool. "
                "If it's a company name, find its primary web domain. "
                "Return the clear Company Name and Domain."
            ),
            expected_output="A JSON-like string containing the verified Company Name and Domain.",
            agent=self.identifier_agent()
        )

    @task
    def enrichment_task(self) -> Task:
        return Task(
            description=(
                "Using the domain from the identification task, use your tools to fetch: "
                "1. Use ApolloEnrichmentTool with {domain} to get the company 'id'. "
                "2. Use that 'id' with JobOpeningsTool and NewsTool to fetch growth signals. "
                "3. Firmographics (Size, Revenue, HQ, Funding). "
                "4. Technographics (Tech stack). "
                "5. Growth signals (Recent job openings and news articles)."
            ),
            expected_output="A comprehensive data summary of the company's current business state.",
            agent=self.enrichment_agent(),
            context=[self.identification_task()] # Depends on identifying the domain first
        )

    @task
    def analysis_task(self) -> Task:
        return Task(
            description=(
                "Review the enrichment data and the website activity signals: {activity_signals}. "
                "Calculate an Intent Score (0.0 - 10.0) based on page visits and company growth. "
                "Determine the 'Intent Stage' and provide 3 tailored sales actions. "
                "Format everything into the required structured output."
            ),
            expected_output="A structured AccountIntelligence report.",
            agent=self.analyst_agent(),
            context=[self.enrichment_task()],
            output_pydantic=AccountIntelligence
        )

    @crew
    def crew(self) -> Crew:
        """Creates the Fello AI Account Intelligence Crew"""
        return Crew(
            agents=self.agents,  
            tasks=self.tasks,    
            process=Process.sequential,
            verbose=True
        )