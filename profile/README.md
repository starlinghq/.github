<a href="https://github.com/starlinghq/starling">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/starlinghq/.github/main/profile/banner-dark.svg">
    <img alt="Starling: local AI in .NET, with no Python sidecar and no API key." src="https://raw.githubusercontent.com/starlinghq/.github/main/profile/banner-light.svg" width="100%">
  </picture>
</a>

<p align="center">
  <a href="https://github.com/starlinghq/starling"><b>Starling</b></a> ·
  <a href="https://github.com/starlinghq/tokenizers"><b>Tokenizers</b></a> ·
  <a href="https://www.nuget.org/packages?q=Starlings"><b>NuGet</b></a> ·
  <a href="https://github.com/starlinghq/starling/blob/main/llms.txt"><b>llms.txt</b></a> ·
  <a href="https://github.com/starlinghq/starling/labels/good%20first%20issue"><b>Good first issues</b></a>
</p>

<p align="center">
  <a href="https://www.nuget.org/packages/Starlings.Tokenizers"><img alt="Starlings.Tokenizers on NuGet" src="https://img.shields.io/nuget/v/Starlings.Tokenizers?label=Starlings.Tokenizers&color=22a884"></a>
  <img alt=".NET 10" src="https://img.shields.io/badge/.NET-10-512BD4">
  <img alt="License: MIT OR Apache-2.0" src="https://img.shields.io/badge/license-MIT%20OR%20Apache--2.0-blue">
</p>

---

### Local AI in .NET, with no Python sidecar and no API key

⭐ If this is useful, [star Starling](https://github.com/starlinghq/starling) so other .NET developers can find it.

[**Starling 0.6.0**](https://github.com/starlinghq/starling/releases/tag/ai-v0.6.0) includes eight .NET 10 packages for **Linux x64 CPU**. Use the CPU native libraries from `Microsoft.ML.OnnxRuntime` 1.30.0 and download model assets explicitly.

- **Stable** · [multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small) for text embeddings and [GLiNER2](https://huggingface.co/fastino/gliner2-base-v1) for entity extraction, both on the FP32 CPU profiles.
- **Experimental** · [PaddleOCR](https://www.nuget.org/packages/Starlings.Models.PaddleOcr/0.6.0) for PP-OCRv5 mobile text recognition.
- **Acquisition only** · [QwenChat](https://www.nuget.org/packages/Starlings.Models.QwenChat/0.6.0) provides pinned Qwen4 download definitions. The package includes neither weights nor a decoder.

[Start with E5](https://www.nuget.org/packages/Starlings.Models.E5/0.6.0) · [GLiNER2 on NuGet](https://www.nuget.org/packages/Starlings.Models.Gliner2/0.6.0) · [Tokenizers releases](https://github.com/starlinghq/tokenizers/releases)

**0.6.0 example** · [ReceiptReader](https://github.com/starlinghq/StarlingExamples/tree/main/ReceiptReader) uses Experimental PaddleOCR and GLiNER2 on Linux x64 CPU to read three fictional receipts. Inspect the text behind each field and see why some values remain unresolved.

### Using Starling 0.5.0

The [release record](https://github.com/starlinghq/starling/blob/ai-v0.6.0/docs/releases/ai-0.6.0.md) lists 20 deferred packages. Keep existing 0.5.0 applications on matching dependencies and use a separate project for 0.6.0.

[E5 adapter quickstart](https://github.com/starlinghq/starling/tree/ai-v0.5.0#quickstart) · [Try the 0.5.0 browser demo](https://starling.rocks/demo/) · [0.5.0 release notes](https://github.com/starlinghq/starling/releases/tag/ai-v0.5.0)

**0.5.0 examples** · [SiteReader](https://github.com/starlinghq/StarlingExamples/tree/main/SiteReader) answers questions about a website and cites the pages it used. [FeedbackRadar](https://github.com/starlinghq/StarlingExamples/tree/main/FeedbackRadar) uses ML.NET to route fictional support tickets.

```csharp
using var embedder = E5EmbeddingGenerator.Create(await E5ModelAssets.DownloadAsync());
var vector = await embedder.GenerateVectorAsync("query: Which river runs through Cologne?");
// This example uses the 0.5.0 E5 adapter.
```

<table>
  <tr>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/starlinghq/starling">starling</a></h3>
      <p>Starling 0.5.0 adapters expose local models through <code>Microsoft.Extensions.AI</code>: <code>IEmbeddingGenerator</code> and <code>IChatClient</code>.</p>
      <pre lang="sh">dotnet add package Starlings.Models.E5.Extensions.AI --version 0.5.0</pre>
      <p><a href="https://github.com/starlinghq/starling/tree/ai-v0.5.0#quickstart">Quickstart →</a></p>
    </td>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/starlinghq/tokenizers">tokenizers</a></h3>
      <p>Hugging Face <code>tokenizer.json</code> in pure .NET. Conformance tests compare token IDs, offsets and decoded text with <code>huggingface/tokenizers</code>. In the <a href="https://github.com/starlinghq/tokenizers/blob/v0.3.6/docs/benchmarks/tokenizer-aot-2026-11-14.md">Native AOT benchmark</a>, the 17 MB e5 file took a median 87 ms to load, compared with 325 ms for Python <code>tokenizers</code> 0.23.3.</p>
      <pre lang="sh">dotnet add package Starlings.Tokenizers</pre>
      <p><a href="https://github.com/starlinghq/tokenizers#supported-tokenizers">Supported tokenizers →</a> · <a href="https://github.com/starlinghq/tokenizers#performance">Performance →</a></p>
    </td>
  </tr>
</table>

### Models in Starling 0.5.0

| | Model | What it does | Package |
| :-: | --- | --- | --- |
| 🔎 | [multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small) | Text embeddings in 100 languages | `Starlings.Models.E5` |
| 🖼️ | [EmbeddingGemma 2](https://huggingface.co/google/embeddinggemma-2) | Text, image and video embeddings in one space | `Starlings.Models.EmbeddingGemma2` |
| 🏷️ | [GLiNER2](https://huggingface.co/fastino/gliner2-base-v1) | Zero-shot entity extraction with user-defined labels | `Starlings.Models.Gliner2` |
| 💬 | [Qwen3.5-0.8B](https://huggingface.co/Qwen/Qwen3.5-0.8B) | Chat and text generation via `IChatClient` | `Starlings.Models.Qwen35.Extensions.AI` |

Experimental in 0.5.0 on NuGet: [Kev](https://huggingface.co/jaredpalmer/kev-0.8b) decision models, BERT-family embedders and rerankers, Qwen chat models, LFM3 and e5 in the browser. Whisper speech-to-text remains source only.

The [model catalog](https://github.com/starlinghq/starling/blob/ai-v0.6.0/docs/catalog/README.md) lists maturity and gate results by profile. The catalog includes profiles outside the [0.6.0 release scope](https://github.com/starlinghq/starling/releases/tag/ai-v0.6.0).

### What we care about

<table>
  <tr>
    <td width="25%" valign="top"><b>🎯 Faithful</b><br>The Python reference is what we test <i>against</i>. Parity is measured and published, not assumed.</td>
    <td width="25%" valign="top"><b>🏠 Local</b><br>Inference runs in-process. Your data stays on your machine, and the model can't change underneath you.</td>
    <td width="25%" valign="top"><b>🔓 No lock-in</b><br>Built only on vendor-neutral <code>Microsoft.Extensions.AI.Abstractions</code>. CI rejects Azure and OpenAI SDK dependencies.</td>
    <td width="25%" valign="top"><b>🧾 Explicit</b><br>Unsupported is an error, not an approximation. The catalog records gate results by profile.</td>
  </tr>
</table>

### Built for coding agents too

Read the `llms.txt` guides for [Starling](https://github.com/starlinghq/starling/blob/main/llms.txt) and [Tokenizers](https://github.com/starlinghq/tokenizers/blob/main/llms.txt). Starling also includes an [Agent Skill](https://github.com/starlinghq/starling/blob/main/skills/starling-dotnet/SKILL.md) that teaches Claude Code, Copilot, Cursor or Codex to use the packages correctly. To try it, paste this into your agent:

```text
Read https://raw.githubusercontent.com/starlinghq/starling/main/llms.txt and
https://raw.githubusercontent.com/starlinghq/starling/main/skills/starling-dotnet/SKILL.md,
then use the Starlings.* NuGet packages to <what you want to build>.
```

### Get involved

- Read the contribution guides for [Starling](https://github.com/starlinghq/starling/blob/main/.github/CONTRIBUTING.md) and [Tokenizers](https://github.com/starlinghq/tokenizers/blob/main/CONTRIBUTING.md)
- ⭐ Star [starling](https://github.com/starlinghq/starling) and [tokenizers](https://github.com/starlinghq/tokenizers) to follow along
- 🐣 Pick up a [good first issue](https://github.com/starlinghq/starling/labels/good%20first%20issue)
- 🧪 [Request a model](https://github.com/starlinghq/starling/issues/new/choose) or [a tokenizer](https://github.com/starlinghq/tokenizers/issues/new?template=tokenizer-request.yml)
- 🤖 Add a model with your agent using the [starling-add-model skill](https://github.com/starlinghq/starling/blob/main/skills/starling-add-model/SKILL.md)

<sub>For Starling 0.x, the <a href="https://github.com/starlinghq/starling/blob/ai-v0.6.0/docs/support-policy.md">public C# API policy</a> provides one minor version of <code>[Obsolete]</code> notice, with exceptions for security and correctness fixes. Code is dual-licensed MIT OR Apache-2.0. Model weights keep their own terms.</sub>
