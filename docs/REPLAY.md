# Replaying a run

`GoingConcernEnv.replay_log(env.log)` restores a saved episode's config and replays its weeks in order; if an engine exception left a week unrecorded, it raises `ValueError` with the original error.

For single weeks, reset with the saved config and pass each entry from `env.log["steps"]` to `replay_step(week)`.

Money in a saved week is in cents (a recorded price of `499` replays as $4.99); for new actions use `step(action)` with dollars.
