import requests
from bs4 import BeautifulSoup
import time
import threading
import queue
import logging
from datetime import datetime
import json
import random
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from streamlit_autorefresh import st_autorefresh

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# Agent Base Class
class Agent:
    def __init__(self, name, logging_agent=None):
        self.name = name
        self.status = "Idle"
        self.logger = logging.getLogger(name)
        self.last_update = datetime.now()
        self.logging_agent = logging_agent

    def update_status(self, status):
        self.status = status
        self.last_update = datetime.now()
        self.logger.info(f"Status changed to: {status}")
        if self.logging_agent:
            self.logging_agent.log_action(self.name, "Status Change", f"New status: {status}")

# Supervisor Agent
class SupervisorAgent(Agent):
    def __init__(self, logging_agent=None):
        super().__init__("Supervisor", logging_agent=logging_agent)
        self.rate_limit = 5  # Max actions per minute
        self.agents = {}

    def register_agent(self, agent):
        self.agents[agent.name] = agent
        self.logger.info(f"Registered agent: {agent.name}")

    def enforce_rate_limit(self):
        time.sleep(60 / self.rate_limit)

    def run(self, task_queue, result_queue):
        self.update_status("Running")

        task_to_agent_map = {
            'search': 'SearchAgent',
            'qualify': 'QualificationAgent',
            'submit': 'SubmissionAgent'
        }

        while True:
            try:
                task = task_queue.get(timeout=10)
                self.logger.info(f"Received task: {task['type']}")

                task_type = task['type']
                if task_type in task_to_agent_map:
                    agent_name = task_to_agent_map[task_type]
                    if agent_name in self.agents:
                        agent = self.agents[agent_name]
                        agent.update_status("Processing")
                        result = agent.run(task['params'])
                        agent.update_status("Idle")
                        result_queue.put(result)
                    else:
                        self.logger.warning(f"No agent registered for task type '{task_type}'")
                else:
                    self.logger.warning(f"Unknown task type: {task_type}")

                self.enforce_rate_limit()

            except queue.Empty:
                self.update_status("Idle")
                break
            except Exception as e:
                self.logger.error(f"Error processing task: {e}")
                self.update_status("Error")

# Search Agent
class SearchAgent(Agent):
    def __init__(self, base_urls, logging_agent=None):
        super().__init__("SearchAgent", logging_agent=logging_agent)
        self.base_urls = base_urls

    def run(self, params):
        self.update_status("Searching")
        if self.logging_agent:
            self.logging_agent.log_action(self.name, "Search Started", f"Searching for claims in {len(self.base_urls)} sources.")
        all_claims = []

        for url in self.base_urls:
            try:
                self.logger.info(f"Scraping {url}")
                if self.logging_agent:
                    self.logging_agent.log_action(self.name, "Scraping URL", f"Scraping {url}")
                # Simulate web scraping
                time.sleep(2)  # Simulate request delay

                # Generate mock claims data
                claims_found = random.randint(1, 5)
                for i in range(claims_found):
                    claim_id = f"{url.split('//')[1].split('.')[0]}-{i+1}"
                    claim = {
                        'id': claim_id,
                        'title': f"Class Action #{i+1} from {url}",
                        'description': f"This is a description of class action lawsuit #{i+1}",
                        'deadline': (datetime.now() + pd.DateOffset(days=random.randint(10, 60))).strftime('%Y-%m-%d'),
                        'potential_compensation': random.randint(50, 1000),
                        'source': url,
                        'found_date': datetime.now().strftime('%Y-%m-%d')
                    }
                    all_claims.append(claim)

                self.logger.info(f"Found {claims_found} claims at {url}")
                if self.logging_agent:
                    self.logging_agent.log_action(self.name, "Claims Found", f"Found {claims_found} claims at {url}")

            except Exception as e:
                self.logger.error(f"Error scraping {url}: {e}")
                if self.logging_agent:
                    self.logging_agent.log_action(self.name, "Error", f"Error scraping {url}: {e}")
                continue

        if self.logging_agent:
            self.logging_agent.log_action(self.name, "Search Completed", f"Found a total of {len(all_claims)} claims.")
        self.update_status("Completed")
        return {'type': 'search_results', 'claims': all_claims}

# Qualification Agent
class QualificationAgent(Agent):
    def __init__(self, logging_agent=None):
        super().__init__("QualificationAgent", logging_agent=logging_agent)
        self.eligibility_criteria = [
            "no evidence required",
            "resident of eligible state",
            "purchased between 2018-2020"
        ]

    def run(self, params):
        self.update_status("Qualifying")
        claims = params.get('claims', [])
        if self.logging_agent:
            self.logging_agent.log_action(self.name, "Qualification Started", f"Starting qualification for {len(claims)} claims.")
        qualified_claims = []

        for claim in claims:
            # Simulate qualification process
            time.sleep(0.5)

            # Randomly qualify claims (simulation)
            if random.random() > 0.3:  # 70% qualification rate
                claim['qualification_status'] = 'qualified'
                claim['qualification_reason'] = 'Meets all eligibility criteria'
                qualified_claims.append(claim)
            else:
                claim['qualification_status'] = 'not qualified'
                claim['qualification_reason'] = 'Does not meet residency requirements'

        if self.logging_agent:
            self.logging_agent.log_action(self.name, "Qualification Completed", f"Qualified {len(qualified_claims)} out of {len(claims)} claims.")
        self.logger.info(f"Qualified {len(qualified_claims)} out of {len(claims)} claims")
        self.update_status("Completed")
        return {'type': 'qualification_results', 'claims': claims}

# Submission Agent
class SubmissionAgent(Agent):
    def __init__(self, logging_agent=None):
        super().__init__("SubmissionAgent", logging_agent=logging_agent)

    def run(self, params):
        self.update_status("Submitting")
        claims = params.get('claims', [])
        if self.logging_agent:
            self.logging_agent.log_action(self.name, "Submission Started", f"Starting submission for {len(claims)} qualified claims.")
        submission_results = []

        for claim in claims:
            if claim.get('qualification_status') == 'qualified':
                # Simulate submission process
                time.sleep(1)

                # Randomly succeed or fail (simulation)
                if random.random() > 0.2:  # 80% success rate
                    result = {
                        'claim_id': claim['id'],
                        'status': 'submitted',
                        'submission_id': f"SUB-{random.randint(10000, 99999)}",
                        'submission_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    }
                else:
                    result = {
                        'claim_id': claim['id'],
                        'status': 'failed',
                        'error': 'Submission server timeout',
                        'submission_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    }

                submission_results.append(result)
                self.logger.info(f"Submitted claim {claim['id']} with status: {result['status']}")
                if self.logging_agent:
                    self.logging_agent.log_action(self.name, "Claim Submitted", f"Claim {claim['id']} submission status: {result['status']}")

        if self.logging_agent:
            self.logging_agent.log_action(self.name, "Submission Completed", f"Processed {len(submission_results)} submissions.")
        self.update_status("Completed")
        return {'type': 'submission_results', 'results': submission_results}

# Logging Agent
class LoggingAgent(Agent):
    def __init__(self):
        super().__init__("LoggingAgent")
        self.logs = []

    def log_action(self, agent_name, action, details):
        log_entry = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'agent': agent_name,
            'action': action,
            'details': details
        }
        self.logs.append(log_entry)
        self.logger.info(f"[{agent_name}] {action}: {details}")

# Initialize the multi-agent system
def initialize_system():
    # Create agents
    logging_agent = LoggingAgent()
    supervisor = SupervisorAgent(logging_agent=logging_agent)
    search_agent = SearchAgent([
        "https://www.claimdepot.com",
        "https://www.classaction.org",
        "https://www.topclassactions.com"
    ], logging_agent=logging_agent)
    qualification_agent = QualificationAgent(logging_agent=logging_agent)
    submission_agent = SubmissionAgent(logging_agent=logging_agent)

    # Register agents with supervisor
    supervisor.register_agent(search_agent)
    supervisor.register_agent(qualification_agent)
    supervisor.register_agent(submission_agent)
    supervisor.register_agent(logging_agent)

    # Create communication queues
    task_queue = queue.Queue()
    result_queue = queue.Queue()

    return {
        'supervisor': supervisor,
        'search_agent': search_agent,
        'qualification_agent': qualification_agent,
        'submission_agent': submission_agent,
        'logging_agent': logging_agent,
        'task_queue': task_queue,
        'result_queue': result_queue
    }

# Streamlit UI
def main():
    st.set_page_config(page_title="Class Action Claim Automation", page_icon="⚖️", layout="wide")

    st.title("⚖️ Class Action Claim Automation System")
    st.markdown("Multi-agent system for automating class action claim discovery and submission")

    # Initialize session state
    if 'system' not in st.session_state:
        st.session_state.system = initialize_system()
        st.session_state.claims = []
        st.session_state.qualified_claims = []
        st.session_state.submission_results = []
        st.session_state.processing = False

    # Auto-refresh every 5 seconds
    st_autorefresh(interval=5000, key="autorefresh")

    # Sidebar for controls
    with st.sidebar:
        st.header("System Controls")

        if st.button("🚀 Start Claim Processing"):
            if not st.session_state.processing:
                st.session_state.processing = True
                # Add search task to queue
                st.session_state.system['task_queue'].put({
                    'type': 'search',
                    'params': {}
                })
                # Start supervisor in a thread
                thread = threading.Thread(target=st.session_state.system['supervisor'].run,
                                        args=(st.session_state.system['task_queue'],
                                              st.session_state.system['result_queue']))
                thread.daemon = True
                thread.start()

        if st.button("⏹️ Stop Processing"):
            st.session_state.processing = False

        st.header("Agent Status")
        agent_key_map = {
            'SearchAgent': 'search_agent',
            'QualificationAgent': 'qualification_agent',
            'SubmissionAgent': 'submission_agent'
        }
        for agent_name, agent_key in agent_key_map.items():
            if agent_key in st.session_state.system:
                agent = st.session_state.system[agent_key]
                status_color = "🟢" if agent.status == "Idle" else "🟡" if agent.status == "Processing" else "🔴"
                st.write(f"{status_color} {agent_name}: {agent.status}")

    # Main content area
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("System Overview")

        # Agent status chart
        agent_names = []
        agent_statuses = []
        for agent_name in ['search_agent', 'qualification_agent', 'submission_agent']:
            if agent_name in st.session_state.system:
                agent = st.session_state.system[agent_name]
                agent_names.append(agent.name)
                status_value = 1 if agent.status == "Idle" else 2 if agent.status == "Processing" else 0
                agent_statuses.append(status_value)

        fig = go.Figure(go.Bar(
            x=agent_statuses,
            y=agent_names,
            orientation='h',
            marker_color=['green' if s == 1 else 'orange' if s == 2 else 'red' for s in agent_statuses]
        ))
        fig.update_layout(
            title="Agent Status",
            xaxis=dict(tickvals=[0, 1, 2], ticktext=['Error', 'Idle', 'Processing']),
            height=300
        )
        st.plotly_chart(fig, use_container_width=True)

        # Claims statistics
        if st.session_state.claims:
            st.subheader("Claims Statistics")
            df = pd.DataFrame(st.session_state.claims)
            status_counts = df['qualification_status'].value_counts() if 'qualification_status' in df.columns else pd.Series()

            if not status_counts.empty:
                fig = px.pie(
                    values=status_counts.values,
                    names=status_counts.index,
                    title="Qualification Status"
                )
                st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Processing Results")

        # Display results from the result queue
        try:
            while True:
                result = st.session_state.system['result_queue'].get_nowait()

                if result['type'] == 'search_results':
                    st.session_state.claims = result['claims']
                    st.success(f"Found {len(result['claims'])} new claims!")

                    # Add qualification task to queue
                    st.session_state.system['task_queue'].put({
                        'type': 'qualify',
                        'params': {'claims': st.session_state.claims}
                    })

                elif result['type'] == 'qualification_results':
                    st.session_state.claims = result['claims'] # Update claims with qualification status
                    st.session_state.qualified_claims = [c for c in result['claims'] if c.get('qualification_status') == 'qualified']
                    st.info(f"Qualified {len(st.session_state.qualified_claims)} claims for submission")

                    # Add submission task to queue
                    if st.session_state.qualified_claims:
                        st.session_state.system['task_queue'].put({
                            'type': 'submit',
                            'params': {'claims': st.session_state.qualified_claims}
                        })

                elif result['type'] == 'submission_results':
                    st.session_state.submission_results = result['results']
                    success_count = sum(1 for r in result['results'] if r['status'] == 'submitted')
                    st.success(f"Successfully submitted {success_count} out of {len(result['results'])} claims")

                    # Reset processing flag
                    st.session_state.processing = False

        except queue.Empty:
            pass

        # Display current claims if available
        if st.session_state.claims:
            st.subheader("Recent Claims")
            df = pd.DataFrame(st.session_state.claims)
            st.dataframe(df[['id', 'title', 'deadline', 'qualification_status'] if 'qualification_status' in df.columns else ['id', 'title', 'deadline']])

    # System logs
    st.subheader("System Logs")
    if st.session_state.system['logging_agent'].logs:
        log_df = pd.DataFrame(st.session_state.system['logging_agent'].logs)
        st.dataframe(log_df.tail(10))
    else:
        st.info("No logs available yet")

if __name__ == "__main__":
    main()
