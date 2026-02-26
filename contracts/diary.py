# v0.1.0
# { "Depends": "py-genlayer:latest" }

from genlayer import *
import json

class AIDiary(gl.Contract):
    texts: DynArray[str]
    moods: DynArray[str]
    summaries: DynArray[str]
    motivations: DynArray[str]
    owners: DynArray[str]

    def __init__(self):
        pass

    @gl.public.write
    def add_entry(self, text: str) -> None:
        caller = str(gl.message.sender_address)

        def leader_fn():
            prompt = f"""A user wrote this diary entry: "{text}"

Respond with ONLY raw JSON in this exact format:
{{"mood": "one of: happy, sad, neutral, excited, anxious, grateful", "summary": "1-2 sentence summary", "motivation": "short warm motivational response, max 2 sentences"}}

No extra text, no markdown, only JSON."""
            result = gl.nondet.exec_prompt(prompt).strip()
            result = result.replace("```json", "").replace("```", "").strip()
            return json.loads(result)

        def validator_fn(leader_result: gl.vm.Result) -> bool:
            if not isinstance(leader_result, gl.vm.Return):
                return False
            data = leader_result.calldata
            return (
                isinstance(data, dict)
                and data.get("mood") in ["happy", "sad", "neutral", "excited", "anxious", "grateful"]
                and isinstance(data.get("summary"), str)
                and len(data.get("summary", "")) > 0
                and isinstance(data.get("motivation"), str)
                and len(data.get("motivation", "")) > 0
            )

        result = gl.vm.run_nondet(leader_fn, validator_fn)

        self.texts.append(text)
        self.moods.append(result["mood"])
        self.summaries.append(result["summary"])
        self.motivations.append(result["motivation"])
        self.owners.append(caller)

    @gl.public.view
    def get_entries(self, wallet: str) -> list[dict[str, str]]:
        result = []
        for i in range(len(self.texts)):
            if self.owners[i].lower() == wallet.lower():
                result.append({
                    "text": self.texts[i],
                    "mood": self.moods[i],
                    "summary": self.summaries[i],
                    "motivation": self.motivations[i],
                })
        return result

    @gl.public.view
    def get_entry_count(self, wallet: str) -> int:
        count = 0
        for i in range(len(self.texts)):
            if self.owners[i].lower() == wallet.lower():
                count += 1
        return count