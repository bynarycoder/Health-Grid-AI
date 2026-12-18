# Manual test checklist

For Yusuf. Run each line against the **deployed URL**, not localhost. Record pass or fail and one line of what you saw. A failure that is written down is worth more than a feature that is not tested.

Test on two devices if possible: a phone and a laptop.

## Accounts and sessions

1. Register with a new email and a password of 8 characters. It should sign you in.
2. Register with the same email again. It should say the email is already registered, and should not sign you in.
3. Register with a 5 character password. It should refuse, with a message that says why.
4. Register with `not-an-email`. It should refuse.
5. Sign out, then sign in with the wrong password. The message must not reveal whether the account exists.
6. Sign in correctly, then refresh the page. You stay signed in.
7. Sign in, close the browser completely, reopen the site. You stay signed in.
8. Sign out. Then press the browser back button. You should not reach your lists.
9. Open the site in a private window where you have never signed in. You should land on the sign-in screen, not on a list.

## Lists

10. Create a list called "Today". It appears immediately with an outstanding count of 0.
11. Rename it to something else. The new name appears after the page updates.
12. Add a second list. Both appear, in the order created.
13. Delete a list. It asks for confirmation first. Cancelling keeps the list.
14. Delete a list that has tasks. Its tasks are gone with it.

## Tasks

15. Add three tasks to a list. Each appears without a page refresh.
16. Tick one. Its text is struck through and the count of outstanding tasks drops by one.
17. Untick it. It returns to outstanding.
18. Edit a task's title. The new title appears.
19. Delete a task. It disappears and the count is correct.
20. Use the Outstanding and Done filters. Each shows the correct subset.
21. Add a task with only spaces. It should be refused, not added as a blank row.
22. The count in the dashboard matches the count inside the list.

## The isolation requirement, which matters most

23. Register a second account in the same browser. Its dashboard must be empty, with none of the first account's lists.
24. While signed in as the second account, paste the address of one of the first account's lists into the address bar. You must get "not found". A 403 that confirms the list exists is also a failure.
25. Sign back in as the first account. All its lists and tasks are still there.

## Mobile and layout

26. On a phone, every button is reachable with one thumb and nothing scrolls sideways.
27. Text is readable without zooming. No input causes the page to zoom when tapped.
28. On a laptop at full width, the content stays centred and does not stretch across the screen.

## Data survival

29. Add a task, wait a few minutes without using the site, then refresh. Data is still there.
30. Ask Bashir when the server last restarted. If the data survived a restart, the database is persistent. If it did not, this is a deployment fix, not a bug in the app, and it must be closed before submission.

## How to report

For each failure: the number, what you did, what you expected, what happened, and a screenshot. Send them in one message rather than one at a time, so we can fix in batches.
