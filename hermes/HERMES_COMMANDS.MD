 Session ──
    /new            - Start a new session (fresh session ID + history) (usage: /new [name])
    /reset          - Start a new session (fresh session ID + history) (alias for /new)
    /clear          - Clear screen and start a new session
    /redraw         - Force a full UI repaint (recovers from terminal drift)
    /history        - Show conversation history
    /save           - Save the current conversation
    /retry          - Retry the last message (resend to agent)
    /undo           - Remove the last user/assistant exchange
    /title          - Set a title for the current session (usage: /title [name])
    /handoff        - Hand off this session to a messaging platform (Telegram, Discord, etc.) (usage: /handoff <platform>)
    /branch         - Branch the current session (explore a different path) (usage: /branch [name])
    /fork           - Branch the current session (explore a different path) (alias for /branch)
    /compress       - Manually compress conversation context (usage: /compress [focus topic])
    /rollback       - List or restore filesystem checkpoints (usage: /rollback [number])
    /snapshot       - Create or restore state snapshots of Hermes config/state (usage: /snapshot [create|restore <id>|prune])
    /snap           - Create or restore state snapshots of Hermes config/state (alias for /snapshot)
    /stop           - Kill all running background processes
    /background     - Run a prompt in the background (usage: /background <prompt>)
    /bg             - Run a prompt in the background (alias for /background)
    /btw            - Run a prompt in the background (alias for /background)
    /agents         - Show active agents and running tasks
    /tasks          - Show active agents and running tasks (alias for /agents)
    /queue          - Queue a prompt for the next turn (doesn't interrupt) (usage: /queue <prompt>)
    /q              - Queue a prompt for the next turn (doesn't interrupt) (alias for /queue)
    /steer          - Inject a message after the next tool call without interrupting (usage: /steer <prompt>)
    /goal           - Set a standing goal Hermes works on across turns until achieved (usage: /goal [text | pause | resume | clear | status])
    /subgoal        - Add or manage extra criteria on the active goal (usage: /subgoal [text | remove N | clear])
    /status         - Show session info
    /resume         - Resume a previously-named session (usage: /resume [name])
    /sessions       - Browse and resume previous sessions

  ── Info ──
    /whoami         - Show your slash command access (admin / user)
    /profile        - Show active profile name and home directory
    /gquota         - Show Google Gemini Code Assist quota usage
    /help           - Show available commands
    /usage          - Show token usage and rate limits for the current session
    /insights       - Show usage insights and analytics (usage: /insights [days])
    /platforms      - Show gateway/messaging platform status
    /gateway        - Show gateway/messaging platform status (alias for /platforms)
    /copy           - Copy the last assistant response to clipboard (usage: /copy [number])
    /paste          - Attach clipboard image from your clipboard
    /image          - Attach a local image file for your next prompt (usage: /image <path>)
    /update         - Update Hermes Agent to the latest version
    /debug          - Upload debug report (system info + logs) and get shareable links

  ── Configuration ──
    /config         - Show current configuration
    /model          - Switch model for this session (usage: /model [model] [--provider name] [--global])
    /provider       - Switch model for this session (alias for /model)
    /codex-runtime  - Toggle codex app-server runtime for OpenAI/Codex models (usage: /codex-runtime [auto|codex_app_server])
    /codex_runtime  - Toggle codex app-server runtime for OpenAI/Codex models (alias for /codex-runtime)
    /personality    - Set a predefined personality (usage: /personality [name])
    /statusbar      - Toggle the context/model status bar
    /sb             - Toggle the context/model status bar (alias for /statusbar)
    /verbose        - Cycle tool progress display: off -> new -> all -> verbose
    /footer         - Toggle gateway runtime-metadata footer on final replies (usage: /footer [on|off|status])
    /yolo           - Toggle YOLO mode (skip all dangerous command approvals)
    /reasoning      - Manage reasoning effort and display (usage: /reasoning [level|show|hide])
    /fast           - Toggle fast mode — OpenAI Priority Processing / Anthropic Fast Mode (Normal/Fast) (usage: /fast [normal|fast|status])
    /skin           - Show or change the display skin/theme (usage: /skin [name])
    /indicator      - Pick the TUI busy-indicator style (usage: /indicator [kaomoji|emoji|unicode|ascii])
    /voice          - Toggle voice mode (usage: /voice [on|off|tts|status])
    /busy           - Control what Enter does while Hermes is working (usage: /busy [queue|steer|interrupt|status])

  ── Tools & Skills ──
    /tools          - Manage tools: /tools [list|disable|enable] [name...] (usage: /tools [list|disable|enable] [name...])
    /toolsets       - List available toolsets
    /skills         - Search, install, inspect, or manage skills
    /bundles        - List skill bundles (aliases /<name> for multiple skills)
    /cron           - Manage scheduled tasks (usage: /cron [subcommand])
    /curator        - Background skill maintenance (status, run, pin, archive, list-archived) (usage: /curator [subcommand])
    /kanban         - Multi-profile collaboration board (tasks, links, comments) (usage: /kanban [subcommand])
    /reload         - Reload .env variables into the running session
    /reload-mcp     - Reload MCP servers from config
    /reload_mcp     - Reload MCP servers from config (alias for /reload-mcp)
    /reload-skills  - Re-scan ~/.hermes/skills/ for newly installed or removed skills
    /reload_skills  - Re-scan ~/.hermes/skills/ for newly installed or removed skills (alias for /reload-skills)
    /browser        - Connect browser tools to your live Chromium-family browser via CDP (usage: /browser [connect|disconnect|status])
    /plugins        - List installed plugins and their status

  ── Exit ──
    /quit           - Exit the CLI (use --delete to also remove session history) (usage: /quit [--delete])
    /exit           - Exit the CLI (use --delete to also remove session history) (alias for /quit)

  ⚡ Skill Commands (93 installed):
    /airtable              - Airtable REST API via curl. Records CRUD, filters, upserts.
    /application-config-centralization - Audit and refactor application environment/runtime config so one module owns resolved paths/URLs while preserving behavior across local, containerized dev, VPS, 
and production modes.
    /architecture-diagram  - Dark-themed SVG architecture/cloud/infra diagrams as HTML.
    /arxiv                 - Search arXiv papers by keyword, author, category, or ID.
    /ascii-art             - ASCII art: pyfiglet, cowsay, boxes, image-to-ascii.
    /ascii-video           - ASCII video: convert video/audio to colored ASCII MP4/GIF.
    /audiocraft-audio-generation - AudioCraft: MusicGen text-to-music, AudioGen text-to-sound.
    /backend-api-contract-scripts - Standardize backend HTTP contract scripts into small endpoint modules plus flows, preserving the real API envelope and using local state files only when the domain 
needs cross-step coordination.
    /backend-flow-audits   - Audit backend workflow implementations end-to-end across routers, services, schemas, persistence, and tests; judge whether one flow is clean and reusable enough to serve as 
the pattern for the next.
    /baoyu-article-illustrator - Article illustrations: type × style × palette consistency.
    /baoyu-comic           - Knowledge comics (知识漫画): educational, biography, tutorial.
    /baoyu-infographic     - Infographics: 21 layouts x 21 styles (信息图, 可视化).
    /blogwatcher           - Monitor blogs and RSS/Atom feeds via blogwatcher-cli tool.
    /claude-code           - Delegate coding to Claude Code CLI (features, PRs).
    /claude-design         - Design one-off HTML artifacts (landing, deck, prototype).
    /codebase-inspection   - Inspect codebases w/ pygount: LOC, languages, ratios.
    /codex                 - Delegate coding to OpenAI Codex CLI (features, PRs).
    /comfyui               - Generate images, video, and audio with ComfyUI — install, launch, manage nodes/models, run workflows with parameter injection. Uses the official comfy-cli for lifecycle and 
direct REST/WebSocket API for execution.
    /conversational-workflow-qa - Audit chat-driven product workflows with a focus on state transitions, recovery paths, proposal generation, and user-like confusion patterns.
    /debugging-hermes-tui-commands - Debug Hermes TUI slash commands: Python, gateway, Ink UI.
    /deployment-reproducibility-audits - Audit Docker/Compose/proxy deployments for reproducibility drift, runtime assumptions, and documentation gaps.
    /design-md             - Author/validate/export Google's DESIGN.md token spec files.
    /docker-compose-env-parity-checks - Verify that Docker Compose stacks actually receive the env vars and feature flags that docs, shell files, or humans assume are active; especially useful before 
debugging AI/model-powered app behavior.
    /dogfood               - Exploratory QA of web apps: find bugs, evidence, reports.
    /domain-structure-audits - Audit growing codebases for domain boundaries, schema placement, shared-vs-specific contracts, and safe migration sequencing.
    /dspy                  - DSPy: declarative LM programs, auto-optimize prompts, RAG.
    /evaluating-llms-harness - lm-eval-harness: benchmark LLMs (MMLU, GSM8K, etc.).
    /excalidraw            - Hand-drawn Excalidraw JSON diagrams (arch, flow, seq).
    /feature-structure-audits - Audit a growing feature area across frontend/backend for domain boundaries, naming clarity, routing/state alignment, and safe staged refactors.
    /gif-search            - Search/download GIFs from Tenor via curl + jq.
    /github-auth           - GitHub auth setup: HTTPS tokens, SSH keys, gh CLI login.
    /github-code-review    - Review PRs: diffs, inline comments via gh or REST.
    /github-issues         - Create, triage, label, assign GitHub issues via gh or REST.
    /github-pr-workflow    - GitHub PR lifecycle: branch, commit, open, CI, merge.
    /github-repo-management - Clone/create/fork repos; manage remotes, releases.
    /godmode               - Jailbreak LLMs: Parseltongue, GODMODE, ULTRAPLINIAN.
    /google-workspace      - Gmail, Calendar, Drive, Docs, Sheets via gws CLI or Python.
    /heartmula             - HeartMuLa: Suno-like song generation from lyrics + tags.
    /hermes-agent          - Configure, extend, or contribute to Hermes Agent.
    /hermes-agent-skill-authoring - Author in-repo SKILL.md: frontmatter, validator, structure.
    /hermes-s6-container-supervision - Modify, debug, or extend the s6-overlay supervision tree inside the Hermes Agent Docker image — adding new services, debugging profile gateways, understanding the 
Architecture B main-program pattern.
    /himalaya              - Himalaya CLI: IMAP/SMTP email from terminal.
    /huggingface-hub       - HuggingFace hf CLI: search/download/upload models, datasets.
    /humanizer             - Humanize text: strip AI-isms and add real voice.
    /ideation              - Generate project ideas via creative constraints.
    /jupyter-live-kernel   - Iterative Python via live Jupyter kernel (hamelnb).
    /kanban-codex-lane     - Use when a Hermes Kanban worker wants to run Codex CLI as an isolated implementation lane while Hermes keeps ownership of task lifecycle, reconciliation, testing, and handoff.
    /kanban-orchestrator   - Decomposition playbook + anti-temptation rules for an orchestrator profile routing work through Kanban. The "don't do the work yourself" rule and the basic lifecycle are 
auto-injected into every kanban worker's system prompt; this skill is the deeper playbook when you're specifically playing the orchestrator role.
    /kanban-worker         - Pitfalls, examples, and edge cases for Hermes Kanban workers. The lifecycle itself is auto-injected into every worker's system prompt as KANBAN_GUIDANCE (from 
agent/prompt_builder.py); this skill is what you load when you want deeper detail on specific scenarios.
    /linear                - Linear: manage issues, projects, teams via GraphQL + curl.
    /llama-cpp             - llama.cpp local GGUF inference + HF Hub model discovery.
    /llm-wiki              - Karpathy's LLM Wiki: build/query interlinked markdown KB.
    /manim-video           - Manim CE animations: 3Blue1Brown math/algo videos.
    /maps                  - Geocode, POIs, routes, timezones via OpenStreetMap/OSRM.
    /minecraft-modpack-server - Host modded Minecraft servers (CurseForge, Modrinth).
    /nano-pdf              - Edit PDF text/typos/titles via nano-pdf CLI (NL prompts).
    /native-mcp            - MCP client: connect servers, register tools (stdio/HTTP).
    /node-inspect-debugger - Debug Node.js via --inspect + Chrome DevTools Protocol CLI.
    /notion                - Notion API + ntn CLI: pages, databases, markdown, Workers.
    /obliteratus           - OBLITERATUS: abliterate LLM refusals (diff-in-means).
    /obsidian              - Read, search, create, and edit notes in the Obsidian vault.
    /ocr-and-documents     - Extract text from PDFs/scans (pymupdf, marker-pdf).
    /opencode              - Delegate coding to OpenCode CLI (features, PR review).
    /openhue               - Control Philips Hue lights, scenes, rooms via OpenHue CLI.
    /p5js                  - p5.js sketches: gen art, shaders, interactive, 3D.
    /pixel-art             - Pixel art w/ era palettes (NES, Game Boy, PICO-8).
    /plan                  - Plan mode: write markdown plan to .hermes/plans/, no exec.
    /pokemon-player        - Play Pokemon via headless emulator + RAM reads.
    /polymarket            - Query Polymarket: markets, prices, orderbooks, history.
    /popular-web-designs   - 54 real design systems (Stripe, Linear, Vercel) as HTML/CSS.
    /powerpoint            - Create, read, edit .pptx decks, slides, notes, templates.
    /pretext               - Use when building creative browser demos with @chenglou/pretext — DOM-free text layout for ASCII art, typographic flow around obstacles, text-as-geometry games, kinetic 
typography, and text-powered generative art. Produces single-file HTML demos by default.
    /python-debugpy        - Debug Python: pdb REPL + debugpy remote (DAP).
    /requesting-code-review - Pre-commit review: security scan, quality gates, auto-fix.
    /research-paper-writing - Write ML papers for NeurIPS/ICML/ICLR: design→submit.
    /segment-anything-model - SAM: zero-shot image segmentation via points, boxes, masks.
    /serving-llms-vllm     - vLLM: high-throughput LLM serving, OpenAI API, quantization.
    /sketch                - Throwaway HTML mockups: 2-3 design variants to compare.
    /songsee               - Audio spectrograms/features (mel, chroma, MFCC) via CLI.
    /songwriting-and-ai-music - Songwriting craft and Suno AI music prompts.
    /spike                 - Throwaway experiments to validate an idea before build.
    /spotify               - Spotify: play, search, queue, manage playlists and devices.
    /subagent-driven-development - Execute plans via delegate_task subagents (2-stage review).
    /systematic-debugging  - 4-phase root cause debugging: understand bugs before fixing.
    /teams-meeting-pipeline - Operate the Teams meeting summary pipeline via Hermes CLI — summarize meetings, inspect pipeline status, replay jobs, manage Microsoft Graph subscriptions.
    /test-driven-development - TDD: enforce RED-GREEN-REFACTOR, tests before code.
    /touchdesigner-mcp     - Control a running TouchDesigner instance via twozero MCP — create operators, set parameters, wire connections, execute Python, build real-time visuals. 36 native tools.
    /webhook-subscriptions - Webhook subscriptions: event-driven agent runs.
    /weights-and-biases    - W&B: log ML experiments, sweeps, model registry, dashboards.
    /writing-plans         - Write implementation plans: bite-sized tasks, paths, code.
    /xurl                  - X/Twitter via xurl CLI: post, search, DM, media, v2 API.
    /youtube-content       - YouTube transcripts to summaries, threads, blogs.
    /yuanbao               - Yuanbao (元宝) groups: @mention users, query info/members.

  Tip: Just type your message to chat with Hermes!
  Multi-line: Alt+Enter for a new line
  Draft editor: Ctrl+G (Alt+G in VSCode/Cursor)
  Paste image: Alt+V (or /paste)

 ⚕ gpt-5.4 │ ctx -- │ [░░░░░░░░░░] -- │ 1m │ ⏲ 0s 
────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
❯ /help
────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
 /help                             Show available commands                                   
 /hermes-agent                     ⚡ Configure, extend, or contribute to Hermes Agent.      
 /heartmula                        ⚡ HeartMuLa: Suno-like song generation from lyrics +...  
 /hermes-agent-skill-authoring     ⚡ Author in-repo SKILL.md: frontmatter, validator, s...  
 /hermes-s6-container-supervision  ⚡ Modify, debug, or extend the s6-overlay supervisio...  