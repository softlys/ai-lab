# AI Lab

[![Project checks](https://github.com/softlys/ai-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/softlys/ai-lab/actions/workflows/ci.yml)

Five Python projects for document processing, retrieval, model evaluation and tool use.

| Project | Purpose | History |
| --- | --- | --- |
| [llm-classifier-service](./llm-classifier-service/) | Classify support tickets and draft replies with Claude. | [Original commits](https://github.com/softlys/ai-lab/commits/74d1891f475ca2f122c6326d3915236e2fd70bee) |
| [rag-knowledge-base](./rag-knowledge-base/) | Answer questions with citations from PDF and text files. | [Original commits](https://github.com/softlys/ai-lab/commits/0595936d77716fd4397f6bc25e4404f7ee272e2f) |
| [ai-document-extractor](./ai-document-extractor/) | Extract validated JSON from invoices, contracts and resumes. | [Original commits](https://github.com/softlys/ai-lab/commits/652b1d0f4ddb16ab6fa59e8427fac6408189fbe6) |
| [llm-eval-platform](./llm-eval-platform/) | Compare model accuracy, latency and cost on the same dataset. | [Original commits](https://github.com/softlys/ai-lab/commits/11ba954e03d5738e2aa50d59a6417836a860da2d) |
| [tool-calling-agent](./tool-calling-agent/) | Connect a language model to calculators, weather and file tools. | [Original commits](https://github.com/softlys/ai-lab/commits/74a58fb21be418b5190b5f92c68cda0757479969) |

## Running a project

Open its folder and follow the local README. Run commands from that directory using a separate virtual environment for each project. The root workflow checks each project in an isolated job.
