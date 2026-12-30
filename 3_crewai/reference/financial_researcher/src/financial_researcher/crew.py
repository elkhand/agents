from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai_tools import SerperDevTool

# Local Splash support: USE_SPLASH=1 runs every agent on the local
# OpenAI-compatible server (hosted_vllm, bare model id, like the
# coursework crews). Otherwise CrewAI's default (OpenAI) is used.
import os
from crewai import LLM

def _llm_kwargs():
    if os.getenv("USE_SPLASH", "") == "1":
        return {"llm": LLM(
            model=os.getenv("SPLASH_MODEL", "unsloth/Muse-Glimmer-1.5-30B-GGUF:Q8_0"),
            provider="hosted_vllm",
            base_url=os.getenv("SPLASH_BASE_URL", "http://127.0.0.1:8000/v1"),
            api_key=os.getenv("SPLASH_API_KEY", "local"),
            temperature=0.2,
        )}
    return {}
# If you want to run a snippet of code before or after the crew starts,
# you can use the @before_kickoff and @after_kickoff decorators
# https://docs.crewai.com/concepts/crews#example-crew-class-with-decorators

@CrewBase
class FinancialResearcher():
    """FinancialResearcher crew"""

    agents: list[BaseAgent]
    tasks: list[Task]

    @agent
    def researcher(self) -> Agent:
        return Agent(**_llm_kwargs(), 
            config=self.agents_config['researcher'],
            verbose=True,
            tools=[SerperDevTool()]
        )

    @agent
    def analyst(self) -> Agent:
        return Agent(**_llm_kwargs(), 
            config=self.agents_config['analyst'],
            verbose=True
        )

    @task
    def research_task(self) -> Task:
        return Task(
            config=self.tasks_config['research_task']
        )

    @task
    def analysis_task(self) -> Task:
        return Task(
            config=self.tasks_config['analysis_task'],
            output_file='output/report.md'
        )

    @crew
    def crew(self) -> Crew:
        """Creates the FinancialResearcher crew"""
        # To learn how to add knowledge sources to your crew, check out the documentation:
        # https://docs.crewai.com/concepts/knowledge#what-is-knowledge

        return Crew(
            agents=self.agents, # Automatically created by the @agent decorator
            tasks=self.tasks, # Automatically created by the @task decorator
            process=Process.sequential,
            verbose=True,
            tracing=True,
            # process=Process.hierarchical, # In case you wanna use that instead https://docs.crewai.com/how-to/Hierarchical/
        )
