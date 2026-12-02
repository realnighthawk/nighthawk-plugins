# Sites the signed-in browser is set up for

The workstation browser reaches the open web. The workstation's own firewall refuses private networks (10/8,
172.16/12, 192.168/16, link-local and cloud metadata), so a site on one of those will not load; say so rather than
routing around it. There is no host allowlist for public sites; the person's own browser profile is the boundary.

| Site | Sign-in page | Where the work usually is | Signed in when |
|---|---|---|---|
| LinkedIn | `https://www.linkedin.com/login` | `https://www.linkedin.com/messaging/`, the person's own profile, `/feed/` | the page shows the person's name or inbox, not "Sign in" |
| Google | `https://accounts.google.com/` | `https://myaccount.google.com/`, `https://mail.google.com/` | the account page or inbox loads, not a sign-in form |
| TikTok | `https://www.tiktok.com/login` | the person's own profile | the person's avatar and "Upload" show |

The sign-in is the person's, on the Workstation screen, in the same browser. There is no profile to create or save: the
Chrome profile on the workstation's disk keeps whatever they sign in to.

## LinkedIn

- Sign-in sometimes asks for an emailed code or a phone prompt. That is the person's to complete on the live desktop.
- LinkedIn is strict about automation. It may show a verification step after a sign-in, or restrict an account that
  behaves like a script. Read slowly, one page at a time, and stop at the first sign of a restriction notice.
- Messages load as a list on the left and the open thread on the right. Read the thread you were asked about; do not open
  every conversation "to be thorough".
- Reading a thread can mark it as read. Say so before opening one if it matters to the person.

## Google

- Sign-in passes through several Google hosts and may land on the country site for the person's location
  (`accounts.google.co.in`); they are all reachable, so let the redirect happen.
- A signed-in Google profile also signs the person in to YouTube and other Google sites. Treat it as the whole account.
