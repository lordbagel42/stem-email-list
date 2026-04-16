import { AIClient } from "./aiClient";

export interface Teacher {
  name: string;
  email: string | null;
  role: string;
  source_url?: string;
  school_address?: string;
  school_website?: string;
}

export class DataExtractor {
  private ai: AIClient;

  constructor(aiClient: AIClient) {
    this.ai = aiClient;
  }

  async extractTeachers(textContent: string): Promise<Teacher[]> {
    const chunkSize = 12000;
    const overlap = 500;
    const chunks: string[] = [];
    for (let i = 0; i < textContent.length; i += chunkSize - overlap) {
      chunks.push(textContent.substring(i, i + chunkSize));
      if (chunks.length >= 12) break;
    }

    const allFound: Teacher[] = [];
    const systemPrompt = `
      Extract ALL STEM teachers (Science, Math, Tech, Engineering) from the text.
      Look for:
      - name: Full name.
      - email: Email address.
      - role: Job title or subject.

      Format: JSON list of objects.
      Example: [{"name": "...", "email": "...", "role": "..."}]

      Only return the JSON list. If no STEM teachers are found, return [].
    `;

    for (let i = 0; i < chunks.length; i++) {
      if (chunks[i].trim().length < 100) continue;
      console.log(`  Analyzing chunk ${i + 1}/${chunks.length}...`);
      const response = await this.ai.complete(`TEXT:\n${chunks[i]}\n\nExtract STEM teachers as JSON.`, systemPrompt);
      if (!response) continue;

      try {
        let cleaned = response.trim();
        cleaned = cleaned.replace(/^```json\s*/, "").replace(/\s*```$/, "");
        const match = cleaned.match(/\[.*\]/s);
        if (match) {
          cleaned = match[0];
        }
        const data = JSON.parse(cleaned);
        if (Array.isArray(data)) {
          allFound.push(...data);
        }
      } catch (e) {}
    }

    const uniqueTeachers = new Map<string, Teacher>();
    for (const t of allFound) {
      if (t.name && t.name.trim()) {
        const key = t.name.toLowerCase().trim();
        if (!uniqueTeachers.has(key)) {
          uniqueTeachers.set(key, t);
        }
      }
    }

    return Array.from(uniqueTeachers.values());
  }

  async extractSchoolAddress(textContent: string): Promise<string> {
    const systemPrompt = "Return ONLY the physical mailing address of the school. If not found, return 'Not found'.";
    const sample = textContent.substring(0, 2000) + "\n...\n" + textContent.substring(textContent.length - 3000);
    const response = await this.ai.complete(`Extract school address:\n\n${sample}`, systemPrompt);
    return response?.trim() || "Not found";
  }
}
