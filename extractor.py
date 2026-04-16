import json
import re
from ai_client import AIClient

class DataExtractor:
    def __init__(self, ai_client=None):
        self.ai = ai_client or AIClient()

    def find_directory_link_ai(self, text_content, base_url):
        system_prompt = f"Identify the absolute URL for the Staff Directory from the list of links. Return ONLY the URL. Base URL is {base_url}."
        prompt = f"Links found on home page:\n\n{text_content[:8000]}"
        response = self.ai.complete(prompt, system_prompt)
        if not response: return None
        response = response.strip()
        match = re.search(r'https?://[^\s<>"]+', response)
        if match:
            return match.group(0)
        return None

    def extract_teachers(self, text_content):
        # Even smaller chunks to ensure we don't hit output token limits if there are many teachers
        chunk_size = 10000
        overlap = 500
        chunks = []
        for i in range(0, len(text_content), chunk_size - overlap):
            chunks.append(text_content[i:i+chunk_size])
            if len(chunks) >= 15: break

        all_found = []

        system_prompt = """
        Extract ALL STEM teachers (Science, Math, Tech, Engineering) from the text.
        Look for:
        - name: Full name.
        - email: Email address.
        - role: Job title or subject.

        Format: JSON list of objects.
        Example: [{"name": "...", "email": "...", "role": "..."}]

        Only return the JSON list. If no STEM teachers are found, return [].
        """

        for i, chunk in enumerate(chunks):
            if len(chunk.strip()) < 100: continue
            print(f"  Analyzing chunk {i+1}/{len(chunks)}...")
            prompt = f"TEXT:\n{chunk}\n\nExtract STEM teachers as JSON."
            response = self.ai.complete(prompt, system_prompt)
            if not response: continue

            try:
                cleaned = response.strip()
                cleaned = re.sub(r'^```json\s*', '', cleaned)
                cleaned = re.sub(r'\s*```$', '', cleaned)
                match = re.search(r'\[.*\]', cleaned, re.DOTALL)
                if match:
                    cleaned = match.group(0)

                data = json.loads(cleaned.strip())
                if isinstance(data, list):
                    all_found.extend(data)
            except Exception:
                pass

        unique_teachers = {}
        for t in all_found:
            name = t.get('name')
            if name and name.strip() and name not in unique_teachers:
                unique_teachers[name] = t

        return list(unique_teachers.values())

    def extract_school_address(self, text_content):
        system_prompt = "Return ONLY the physical mailing address of the school. If not found, return 'Not found'."
        sample = text_content[:2000] + "\n...\n" + text_content[-3000:]
        prompt = f"Extract school address:\n\n{sample}"
        response = self.ai.complete(prompt, system_prompt)
        return response.strip() if response else "Not found"
