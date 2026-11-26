# OmoideScene · おもいでシーン

**English** | [日本語](README.ja.md)

![Conversation interface with a riverside scene and fictional Japanese dialogue.](docs/screenshots/03-riverside-conversation.png)

**Master’s research · April 2023 – March 2025**

Inspire: **Can a generated image become the next turn in a reminiscence conversation?**

OmoideScene is a reminiscence support prototype developed during my master’s research. It turns details shared in photo-and-voice conversations into generated scenes that can develop over successive turns. The project examines how these images can support conversation with older adults living with late-stage dementia, and how cultural context and visual clarity affect the experience.

## 日本語概要

- **期間：** 2023年4月–2025年3月（修士研究）。
- **概要：** 写真と音声対話から場面を生成し、認知症のある高齢の方の回想を支援する修士研究プロジェクト。
- **担当：** 研究課題の設定・システム設計、Vue／Flaskによる実装、参加者実験・インタビュー、第一著者としての論文執筆。
- **技術：** Vue 3、Flask、Socket.IO、画像認識・音声処理・生成AI、PDF出力。
- **成果：** 対話型プロトタイプの開発と、後期認知症高齢者・ケアに携わる方を対象とした研究を UMAP Adjunct ’25 で発表。

Research prototype · UMAP Adjunct ’25 · [Read the paper](https://doi.org/10.1145/3708319.3733691)



[My role](#my-role) · [Idea](#the-idea) · [Walkthrough](#how-the-idea-is-built) · [Findings](#study-and-findings) · [Architecture](#architecture) · [Notes](#prototype-and-showcase-notes) · [Setup](docs/DEVELOPMENT.md)

## My role

- **Research and system design:** Defined the research questions and designed the image-and-voice reminiscence support system.
- **Implementation:** Built the Vue frontend and Flask backend, integrating photo analysis, speech processing, conversation and image generation.
- **User study:** Conducted participant experiments and interviews.
- **Publication:** Wrote the research paper as first author.

## The idea

Three design choices give the idea its form:

- **Start with speech.** A photograph and the person's spoken words provide context for both questions and images. Voice input lets the interaction build on conversation, with a caregiver available to help operate the interface.
- **Let details accumulate.** A person may share a scene in fragments. The system can incorporate later details into new image prompts, allowing the visual scene to develop across several turns.
- **Make visual style a choice.** Black-and-white, sepia and full-colour options let the person and caregiver choose a tone for the scene. The interface's era labels describe style presets; cultural and historical fit remain separate questions for the research.

The design asks what makes a generated scene meaningful to the individual seeing it. That question becomes especially important when a person finds it difficult to explain what an image gets wrong.

## How the idea is built

The screenshots follow one fictional story about family walks, cherry blossoms and a picnic by a river. All images are AI-created illustrations, and no participant material is shown.

### 01 · A photograph with its own recordings

Each selected photo can hold its own voice recordings. Image analysis of the photo and speech processing of the recordings give the conversation its starting context.

![Photo selection and recording controls in the Japanese interface, using a black-and-white riverside illustration.](docs/screenshots/01-riverside-photo.png)

### 02 · Choosing how the scene looks

The selected style shapes later images. Here, a black-and-white riverside picture leads into a full-colour scene, keeping the setting connected to the conversation.

![The three existing visual style choices: black and white, sepia and colour.](docs/screenshots/02-colour-style.png)

### 03 · A conversation that produces pictures

Follow-up questions and image prompts draw on the details shared so far. When new details call for a different scene, the image can be updated. Generation can be paused so that a picture stays in place. Earlier images can be revisited, speech can be played back, and the transcript can be shown or hidden.

![Conversation interface with an illustrative spring landscape and fictional Japanese dialogue about walking with family.](docs/screenshots/03-riverside-conversation.png)

### 04 · Memory card

Images and transcripts of the person’s speech, with punctuation and extraneous symbols tidied by GPT-4o, are exported as a printable PDF. The text is processed rather than a verbatim transcript. The session leaves behind an artefact that can start another conversation.

<img src="docs/screenshots/04-riverside-memory-card.png" alt="A rendered A4 PDF page with the illustrative landscape and fictional Japanese memory captions." width="520">

## Study and findings

**[The Kimono Era Has Long Passed: Generative AI-Assisted Reminiscence Therapy for Individuals with Late-Stage Dementia](https://doi.org/10.1145/3708319.3733691)**

Liuru Nan, Panote Siriaraya, Wan Jou She, Noriaki Kuwahara. *UMAP Adjunct ’25*, 2025, pp. 114–119.

[ACM Digital Library](https://dl.acm.org/doi/10.1145/3708319.3733691) · [Abstract (ACM SIGWEB)](https://www.sigweb.org/toc/umap25b.html)

The study involved four pairs of participants: people aged 90 and over with late-stage dementia, each accompanied by a caregiver. The study version used Azure Computer Vision for photo analysis, Azure Cognitive Services to convert voice input into generative prompts, and GPT-4o and Stable Diffusion for conversation and image generation.

From caregiver interviews:

- **Cultural misrepresentation was problematic.** Generated scenes did not always fit the cultural context they were meant to evoke.
- **Generated images were not always legible.** Participants could struggle to infer meaning from them.
- **Iterative generation deserves further investigation.** The authors suggest that building up images step by step may better accommodate difficulty expressing a scene fully.

These are exploratory, interview-based observations from a small study. They do not establish therapeutic efficacy.

## Open design questions

The findings suggest questions for further design work:

- How can a person’s cultural and generational context guide image generation?
- When is a simpler, more legible image more useful than a detailed one?
- Who should set the pace of regeneration, and how could a caregiver signal that a picture is “close enough”?

Cultural appropriateness, image clarity and the pace of generation remain open design challenges.

## Architecture

Photo analysis and speech transcription supply context to the conversational model. Shared details and the chosen style inform image prompts; Socket.IO carries conversation and image updates back to the client. Captions and PDF export preserve a trace of the session.

| Layer | Implementation |
| --- | --- |
| Client | Vue 3, Element Plus, browser recording APIs |
| Server | Flask, Socket.IO for real-time conversation and image updates |
| AI services | Image analysis, speech processing, LLM conversation, image generation (OpenAI and Azure integrations, configured via environment) |
| Export | Captioned images to printable PDF (Pillow, ReportLab) |

## Prototype and showcase notes

The published study used **Stable Diffusion** for image generation. The public version's model choices are determined by the code: `project_env/ImageGenerate.py` currently specifies `dall-e-3`, and `project_env/ConnectOpenAI.py` specifies `gpt-4o`. `ConnectSDAPI.py` remains an alternative image service integration. These are separate from the study's model configuration.

This public version is intended for research exploration and local development. Its external services require configuration, and its behaviour may differ from the study version. Clinical effectiveness has not been established by the exploratory study.

The screenshots use illustrative images and fictional dialogue prepared locally. No participant photos, voices or personal stories are included, and live AI services were not invoked for the captures. See the [screenshot notes](docs/SCREENSHOTS.md) for details.

## Run locally

Environment variables, setup and public-file checks are in [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md). Secrets, uploads, recordings and logs are kept out of the repository.
