# yai — YEETUZ-X tiny terminal AI agent

Tiny coding assistant + agent. One Python file, zero pip deps. The model runs
in Ollama (local or cloud); cloud models use no RAM/storage on this machine.

## Usage
    yai                         # interactive chat
    yai "prompt here"           # one-shot
    cat file.py | yai "fix"     # pipe stdin as context
    yai -f a.py -f b.py "..."   # read files into context (repeatable)
    yai -a "..."                # AGENT: read/write files and run shell commands
    yai -a -l "..."             # agent with local uncensored model
    yai -p                      # pick model from a numbered menu, then chat
    yai -m <model> "..."        # pick model directly
    yai --models                # list models

## Switching models (easy)
- `yai -p` shows a numbered menu at startup (also the desktop icon does this).
- In chat: `/pick` (or `/p`) numbered menu, `/cloud`, `/local`, `/model <name>`.
- Menu accepts a number or a partial name (e.g. `abliterate`).

## Desktop icon
An app entry "yai" is installed (GNOME menu + ~/Skrivebord). It opens a
terminal, shows the model picker, then drops into chat. Files:
    ~/yeetuz-ai/yai-launch.sh   launcher (opens gnome-terminal)
    ~/yeetuz-ai/yai.svg         lime icon
    ~/.local/share/applications/yai.desktop

## Light on the PC
- **RAM discipline:** local models are unloaded from memory ~30s after use
  (`keep_alive_local`), and on exit; cloud models keep 5m. `/unload` frees RAM now.
- **Auto-trim:** long chats are trimmed to system + last `max_history` (24)
  messages, so RAM/context stay bounded on the small local model.
- Config keys: `keep_alive`, `keep_alive_local`, `max_history`.

## Agent mode (-a)
Five tools the model drives itself: read_file, write_file, edit_file,
list_dir, run_shell. It prefers edit_file (search/replace) over rewriting a
whole file, which is faster, more reliable, and uses fewer tokens.
- Cloud models use native tool-calling. Local models use a text protocol
  (slower on CPU).
- Every action is printed with a ⚡ line, so you see each command.
- A repeated identical action stops the loop automatically.

### Shell safety
Shell commands ask for confirmation by default — you approve each command
before it runs. Configure in `~/.config/yeetuz-ai/config.json`:

    "confirm_shell": true     # ask y/N before each command (default)
    "confirm_shell": false    # run without prompting (your choice, higher risk)
    "shell_timeout": 120      # seconds before a command is killed

Confirmation only works in an interactive terminal. Run the agent in the
directory you intend it to act on.

## Chat commands
    /agent    toggle agent (files + shell)
    /pick     numbered model menu   |   /cloud   |   /local   |   /model X
    /models   list                  |   /unload  free RAM (drop model)
    /temp 0.7 |  /clear  reset  |  /system set prompt  |  /save  |  /exit
Arrow keys give command history (saved to ~/.config/yeetuz-ai/history).

## Models
    deepseek-v4.1-flash:cloud   cloud, fast, strong coder  <- default/agent
    qwen2.5-coder-abliterate:3b local, uncensored, small; slow agent on CPU
    qwen2.5-coder-abliterate:7b local, uncensored; needs more RAM
    dolphin-mistral / pentest   local, uncensored

Config: ~/.config/yeetuz-ai/config.json

## oq — targeted-context retriever (faster answers)

`oq` sits next to `yai`. Instead of feeding whole files to the RAM-starved
CPU model, it indexes your files once (embeddings via `nomic-embed-text`), then
per question retrieves ONLY the few most relevant chunks and sends a tiny prompt.
Smaller context = much faster replies + far less RAM.

    oq index ~/some/project     # build/update index (incremental; only changed files re-embed)
    oq "your question"          # retrieve top chunks + answer
    oq -s "your question"       # show retrieved context only, no generation
    oq -k 8 "q..."              # more chunks
    oq -m huihui_ai/qwen2.5-coder-abliterate:7b-instruct-q4_K_M "q..."  # bigger model
    oq status                   # index stats
    oq forget ~/some/project    # drop a root

Defaults: embed=`nomic-embed-text`, gen=`qwen2.5-coder-abliterate:1.5b` (small/fast).
Index lives at `~/.config/yeetuz-ai/oq_index.json`. Edit the `"cfg"` block there
to change models, `top_k`, `ctx_char_budget`, `num_ctx`, `keep_alive`.

## Tester

```sh
pip install pytest   # eneste avhengighet, kun for tester
pytest -q tests
```

Dekker atomiske filskrivinger (`edit`/`write` kan ikke etterlate en halv fil) og at timeouts mot Ollama ikke krasjer REPL-en.
