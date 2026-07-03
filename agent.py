import re
import datetime
import ollama
from typing import List, Dict, Any
from prompts import PLANNER_PROMPT
from tools import generate_word_document, mock_research

class AutonomousAgent:
    def __init__(self, model="llama3.2"):
        self.model = model
        self.plan = []
        self.results = []
        self.conversation_history = []

    def plan_tasks(self, request: str) -> List[str]:
        prompt = PLANNER_PROMPT.format(request=request)
        response = ollama.chat(
            model=self.model,
            messages=[{"role": "user", "content": prompt}]
        )
        plan_text = response['message']['content']
        try:
            plan = eval(plan_text) if plan_text.strip().startswith('[') else []
        except:
            lines = plan_text.strip().split('\n')
            plan = []
            for line in lines:
                line = re.sub(r'^\d+\.\s*', '', line)
                line = re.sub(r'^-\s*', '', line)
                if line.strip():
                    plan.append(line.strip())
        self.plan = plan
        self.conversation_history.append({"role": "assistant", "content": f"Plan: {plan}"})
        return plan

    def execute_task(self, task: str) -> str:
        if "research" in task.lower() or "gather" in task.lower():
            result = mock_research(task)
        elif "draft" in task.lower() or "write" in task.lower() or "create" in task.lower():
            result = f"Draft created for: {task}"
        else:
            result = f"Executed: {task}"
        self.results.append({"task": task, "result": result})
        self.conversation_history.append(
            {"role": "assistant", "content": f"Executed: {task} -> {result}"}
        )
        return result

    def reflect_and_improve(self) -> str:
        reflection_prompt = f"""
You are a reflective agent. Review the following plan and execution results.
Plan: {self.plan}
Results: {self.results}
Is the plan complete? If not, suggest an additional task to improve the final output.
If it's complete, reply with 'COMPLETE'.
Additional task (if any):
"""
        response = ollama.chat(
            model=self.model,
            messages=[{"role": "user", "content": reflection_prompt}]
        )
        suggestion = response['message']['content'].strip()
        if suggestion.upper() != "COMPLETE" and suggestion:
            extra_result = self.execute_task(suggestion)
            return f"Reflection added task: {suggestion} -> {extra_result}"
        return "No additional tasks needed."

    def generate_final_document(self, request: str) -> str:
        content_parts = [f"Request: {request}"]
        for item in self.results:
            content_parts.append(f"Task: {item['task']}\nResult: {item['result']}")
        synthesis_prompt = f"""
You are a professional report writer. Based on the following raw data, create a well‑structured business document (proposal, minutes, report, etc.).
Use appropriate headings, bullet points, and professional language.

Request: {request}

Execution summary:
{chr(10).join(content_parts)}

Document:
"""
        response = ollama.chat(
            model=self.model,
            messages=[{"role": "user", "content": synthesis_prompt}]
        )
        final_text = response['message']['content']
        filename = f"output_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
        filepath = generate_word_document(final_text, filename)
        return filepath

    def run(self, request: str) -> Dict[str, Any]:
        plan = self.plan_tasks(request)
        for task in plan:
            self.execute_task(task)
        reflection_msg = self.reflect_and_improve()
        doc_path = self.generate_final_document(request)
        return {
            "plan": plan,
            "results": self.results,
            "reflection": reflection_msg,
            "document_path": doc_path
        }