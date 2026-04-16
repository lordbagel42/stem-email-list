import OpenAI from "openai";
import dotenv from "dotenv";

dotenv.config();

export class AIClient {
  private client: OpenAI;
  private model: string = "qwen/qwen3-32b";

  constructor(apiKey?: string) {
    const key = apiKey || process.env.HACKCLUB_AI_KEY;
    if (!key) {
      throw new Error("HACKCLUB_AI_KEY is not set");
    }
    this.client = new OpenAI({
      apiKey: key,
      baseURL: "https://ai.hackclub.com/proxy/v1",
    });
  }

  async complete(prompt: string, systemPrompt: string = "You are a helpful assistant."): Promise<string | null> {
    try {
      const response = await this.client.chat.completions.create({
        model: this.model,
        messages: [
          { role: "system", content: systemPrompt },
          { role: "user", content: prompt },
        ],
      });
      return response.choices[0].message.content;
    } catch (error) {
      console.error("Error calling AI:", error);
      return null;
    }
  }
}
