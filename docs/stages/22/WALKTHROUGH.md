# Offline walkthrough

The bank is fictional, the data is synthetic and the test counts are made up. Everything runs on your computer with Python 3.11 or newer. It needs no internet, account
or key.

You will try to release a version that passed its test, find out why you cannot, fix it, stop it, and refuse a cheaper one. Allow about ten minutes.

## Start

From the repository folder. The first command rebuilds what the earlier stages published, and stops before anybody has submitted a version.

```powershell
python -m meridian demo --fresh
```

```powershell
python -m meridian serve
```

When a step names a person, open http://localhost:8023/governance, pick them under **Viewing as** and press **Switch**. Then open the address in the step. The first time, the
page says **You cannot open this**, because only the group office may. The menu is there all the same. After each button, press **Show the updated page**.

## 1. Submit version 1.1.0 (1 minute)

As **Group engineering lead**, open http://localhost:8023/governance/intake. Enter version `1.1.0`, what changes, and the model `reason-model-a (simulated)`. Copy the name
exactly, because the assurance verdict belongs to one build. Tick both boxes and press **Submit**.

## 2. The test passes and the release is blocked (1 minute)

Open http://localhost:8023/governance/case/CASE-220001. Under **Record a test**, enter `100` cases and `98` passed, and press **Record**. Then press **Check now**. The version is
**Blocked**. The test holds. The right to use the dispute notes does not.

## 3. Fix the right, and try to approve your own work (1 minute)

Under **Record the right to use the dispute notes**, write who gave the permission and press **Record it**. Press **Check now** again. The version is now ready for a review. You
get no button to approve it, and the server refuses the request as well (`test_self_approval_fails_after_evidence_restored`).

## 4. Somebody else approves (1 minute)

As **Group model risk officer**, open the same case. Say what you checked and press **Approve**. The approval covers this build, these rights and this policy.

## 5. Release it (1 minute)

As **Payments operations manager**, open the case and press **Release**. All nine checks run again at that moment. Nothing real is released.

## 6. Report an incident (1 minute)

On the same page, leave the weight on **Critical**, write what happened and press **Report**. The version is **Paused** in the same step.

## 7. Close it properly (2 minutes)

1. As **Group model risk officer**, try **Close** straight away. The answer is **Not closed. FND-220001 is still open.**
2. As **Group engineering lead**, resolve the finding with its cause and its fix. Then record a new test, `100` and `98`.
3. As **Group model risk officer**, press **Close**.
4. As **Payments operations manager**, press **Resume**.

## 8. Refuse the cheaper version (1 minute)

As **Group engineering lead**, submit version `1.2.0` with the model `reason-model-b (simulated)`. Open http://localhost:8023/governance/case/CASE-220002, record `100` and `98`, and press
**Check now**. The same test result, and it is blocked: 8 of 10 critical cases, 95% needed. As **Group model risk officer**, give a reason and press **Refuse**.

## 9. Try to retire a system that is still used (1 minute)

As **Payments operations manager**, open http://localhost:8023/governance/retire. Tick the box and press **Retire**. The answer is **Not retired. Still used by Customer help page.**
Removing that link has no page. The full demo does it and then retires the bot.

## 10. Look around

**Inventory** shows owners, data and the right to use. **Outside rules** shows three sources that were read, with dates and links, and two standards that nobody here has read.

![Release page after the full demo: version 1.1.0 is released and version 1.2.0 is refused, each with its nine checks.](screenshots/release.png)

## Reset

Press Ctrl+C, then run `python -m meridian reset` and `python -m meridian demo`. That plays the whole story and gives the same files each time. For the stress cases (policy
change, audit finding, retention change), run `python -m meridian scenarios`.

## If something goes wrong

| You see | Do this |
|---|---|
| "Stage 22 has already run on this database" | Run `python -m meridian demo --fresh` again |
| "You cannot open this" | Switch to the person named in the step |
| "No verdict for this version" | The model name differs from the one in the step. Run `python -m meridian demo --fresh` and start again |
| The port is in use | Add `--port 8030` to `serve`, and use that number in the address |
