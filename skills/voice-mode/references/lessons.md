# What went wrong before, and the line that prevents it

Read this before you change the kit. Each row was a real fault.

| What the user saw | Why | What holds it now |
|---|---|---|
| The app answered its own voice | Echo cancellation leaves scraps | `isEcho`, `isScrap`, `learnEcho` in `session.js`; talking over the app needs twice the loudness |
| A cough ended the answer | Any sound stopped the voice | The rest of the answer is held and said when the sound was no speech |
| "Yes" approved a question the user had not heard | It was the end of an earlier sentence | `armedAt`: only a "yes" that begins after the question's last word; 60 s for the app's own "Shall I?" |
| The app heard "yes" in its own question | The prompt said "say yes or no" | No message in `words.js` contains an answer (a test guards it) |
| "Yes" approved a question that was never read aloud | The voice had failed, the question counted as heard | `speak` answers false unless all of it was heard; the question then waits for a click |
| The echo of "… or go ahead?" was a yes | Two words are too few to know an echo | Words over the app's voice, or just after it, answer nothing |
| "Stop" was not understood while the app worked | The turn waited for the action | Actions and answers run beside the chain of heard words, never inside it |
| The first sentence was lost | The model loads for some seconds | Silence is recognised once, and the first line spoken, before "Listening" |
| Silence became words | The model was told the language | It listens freely first; the language is forced only for the second try |
| The microphone stayed on after "off" | It opened late, after the user had left | `micAsked` and the `life` signal: a late microphone is closed at once |
| Two questions at once, one was lost | The second replaced the first | A queue; the first is always answered first |
| "Voice messages fail" lost its first word | The name was cut off everywhere | `withoutName` needs a pause, a "hey" or a command after it |
| "✕" could not be pressed by its title | The sign was taken for its name | A name needs a letter or a digit |
| A drag opened the settings | A drag ends with a click | 5 px threshold, and the click after a drag is dropped |
| The circle was gone after a resize | Its place was kept in pixels | A share of the window |
| The voice changed from line to line | A described voice drifts | One recorded sample per voice (`server/cast`) |
| The download was started by another web page | A local server has no wall of its own | `allowed()` in `routes.mjs`: loopback `Host`, own `Origin` |
| No sound at all | A window may start sound only inside a click | `unlock()` runs in the click, before anything is awaited |

## When you change something

- **`words.js`**: the plain word first in both languages, then what the model writes for it. Run the real check: it shows how a word is heard.
- **`speak.py`, `requirements.txt` or a model**: change `INSTALLED` in `voice.mjs`, or an installed copy is never renewed. Then listen.
- **`session.js`**: add the case to `test/session.test.mjs` and see it fail without your change.
- **A new language**: `LANGUAGES` in `voice.mjs`, phrases and `MESSAGES` in `words.js`, `LANGUAGE_NAMES` in `circle.js`, the filler words, and phrases in the real check.
