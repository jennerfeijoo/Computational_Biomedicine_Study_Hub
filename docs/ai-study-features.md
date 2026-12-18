# AI study features

## Flashcards

Each module includes cards derived from its localized concepts. Generated cards are stored in `ai_learning.sqlite3` together with a SHA-256 hash of the source context. Each background job reads the current model preferences and opens its own SQLite connection.

## Mixed practice

The desktop assessment workspace includes four course tabs and a separate mixed-practice tab. An offline session samples the authored question banks. Each selected module contributes at least one item. The optional generator can also create short-reasoning tasks from authored material. Sessions resume per course using the stored question IDs, position, draft and score. Starting a new session replaces the active one for that course while keeping recorded answers.

Multiple-choice answers are deterministic. Short reasoning answers are graded by the configured Ollama model against the generated reference answer and rubric. Every attempt updates module-level performance.

Reinforcement weights are computed per selected module:

- no history: neutral weight;
- accuracy below 50%: progressively higher weight;
- accuracy above 50%: progressively lower weight;
- weights are normalized across the selected modules.

The weight is sent to the generator as an instruction; it is not shown to the learner.

## Programming feedback

The programming section appears for modules with code activities and uses authored `PracticeExercise` prompts and starter code. Submitted code is sent to the configured Ollama model with the exercise prompt. The response is schema-constrained and rendered in exactly four sections:

1. Corrección
2. Complejidad y eficiencia
3. Buenas prácticas
4. Sugerencia de mejora

The full source and structured feedback are persisted for later review.

## Persistence boundary

AI-generated learning artifacts live in `ai_learning.sqlite3` and are deliberately separated from deterministic mastery in `learning_progress.sqlite3`. AI observations and feedback therefore do not silently mutate official mastery state.

## Migration

The SQL contract is stored at `src/computational_biomedicine_study_hub/storage/migrations/004_ai_learning.sql`. The runtime migration is implemented by `AILearningStore` and uses SQLite `PRAGMA user_version`.
