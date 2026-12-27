# Acceptance Checklist

## Model and hosting (#1)
- [ ] Phi-4-mini-instruct loads at runtime, with no weights committed to Git
- [ ] The app responds in a reasonable time (limit to be agreed with AI/ML)
- [ ] If the free tier is too slow, the fallback is documented

## Chat UI (#2)
- [ ] The app opens as a Gradio chat in the browser
- [ ] A notice tells the user they are talking to an AI
- [ ] A loading indicator shows while the model replies
- [ ] The assistant asks about need, budget and timing
- [ ] Earlier answers in the same chat are remembered
- [ ] Empty input and model errors show a clear message, not a crash

## Lead summary (#3)
- [ ] After the chat, a summary is produced
- [ ] Each field (need, budget, timing) is labelled Stated, Uncertain or Missing
- [ ] Complete chat: all fields labelled Stated, with the exact values given
- [ ] Incomplete chat: vague answers are labelled Uncertain, absent ones Missing
- [ ] The summary lists the missing or uncertain items in one line
- [ ] The model never invents a quantity, budget or date

## Quality and compliance (#4, #5)
- [ ] Tested with made-up conversations only, no real customer data
- [ ] No Gemini, Claude, OpenAI, Grok or Copilot calls or keys in the repo
- [ ] No secrets or model weights (.bin, .safetensors, .pt, .gguf) in Git
- [ ] CI runs lightweight checks without downloading model weights
- [ ] README lists all members, subteams and roles; CONTRIBUTING, LICENSE and requirements.txt exist
- [ ] At least 5 Issues, and PRs reviewed by QA
