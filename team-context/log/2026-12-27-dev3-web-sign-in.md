# Sign-in page connected

- Who: Dev 3
- Branch / PR: `feat/web-sign-in`, built on PR #10

## Done

- `/login` starts Google sign-in and explains each way it can fail
- The menu shows who is signed in, with sign out; signed-out students get a sign-in link
- Panels that need sign-in link to `/login`; a 403 now says "Not allowed" instead of "Sign-in needed"
- `next dev` shows a development sign-in form. It needs `DEV_SIGN_IN=true` in `backend/.env`, and production builds leave it out
- Checked in a browser at phone and desktop widths: sign in, sign out, Google not set up, API down

## Not done, or decided against

- Not tried with real Google: there is no client yet
- Admin links are not hidden from students. The API must refuse them; hiding links protects nothing

## Next

- `/me/profile` and the profile page
