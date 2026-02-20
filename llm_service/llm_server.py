import asyncio
import torch
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, field_validator
import uvicorn
from transformers import AutoTokenizer, AutoModelForCausalLM

MODEL_ID = "google/gemma-3-4b-it"

app = FastAPI()


class PromptRequest(BaseModel):
    prompt: str
    max_new_tokens: int = 200
    temperature: float = 0.7

    @field_validator("temperature")
    @classmethod
    def temperature_must_be_valid(cls, v):
        if not (0.0 < v <= 2.0):
            raise ValueError("temperature must be between 0.01 and 2.0")
        return v

    @field_validator("max_new_tokens")
    @classmethod
    def tokens_must_be_positive(cls, v):
        if v < 1 or v > 2048:
            raise ValueError("max_new_tokens must be between 1 and 2048")
        return v


class TextResponse(BaseModel):
    response: str


token = os.getenv("HF_TOKEN")
tokenizer = None
model = None
device = "cuda"


@app.on_event("startup")
async def load_model():
    global tokenizer, model

    loop = asyncio.get_running_loop()
    await loop.run_in_executor(None, _load_sync)


def _load_sync():
    global tokenizer, model

    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, token=token)
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype=torch.bfloat16, device_map="auto", token=token)

    model.eval()
    print("==========>>>>>>>>>Model loaded successfully")


def _generate_sync(prompt: str, max_new_tokens: int, temperature: float):

    temperature = max(temperature, 0.01)
    do_sample = temperature > 0.0

    messages = [
        {"role": "user", "content": prompt}
    ]

    text = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )

    inputs = tokenizer(text, return_tensors="pt").to(model.device)

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            temperature=temperature if do_sample else None,
            do_sample=do_sample,
            pad_token_id=tokenizer.eos_token_id,
            top_p=0.95,
            top_k=50,
        )

    output_text = tokenizer.decode(
        outputs[0][inputs["input_ids"].shape[-1]:],
        skip_special_tokens=True
    )

    return output_text.strip()


async def generate_async(prompt: str, max_new_tokens: int, temperature: float):
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(
        None,
        _generate_sync,
        prompt,
        max_new_tokens,
        temperature
    )


@app.post("/generate", response_model=TextResponse)
async def generate(data: PromptRequest):
    try:
        result = await generate_async(
            data.prompt,
            data.max_new_tokens,
            data.temperature
        )
        return {"response": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8008)