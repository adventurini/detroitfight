// Saves a summer camp inquiry in the gym's HighLevel account (location 5bVqPk3IPZiE4m0X8Reo).
// Called by the form on /summer-camp and /pt/summer-camp. It does not use the trial webhook on purpose:
// that workflow answers with "What day works best for your first class?" and opens a free trial lead.
// What it writes: the parent as a contact, the tag "summer camp inquiry", a note with the answers and a task for Sean.
// It sends no text and no email. Needs GHL_TOKEN (contacts.write), the same variable as api/book.js.
// This file is copied from sync/library/assets/api: edit it there.

const LOCATION_ID = '5bVqPk3IPZiE4m0X8Reo';
const API = 'https://services.leadconnectorhq.com';
const TAG = 'summer camp inquiry';
const OWNER = 'IyTU9MtG9BPlNtmQ5LiS';                 // Sean Goolsby, who owns the inbox
const FIELDS = { marketing: 'dNsQnhZdugxYnA0die0i', service: '0UTyDS1tdZHbQYkrW2sv', language: 'FWUyP8bsiPHrvVfGOYmi' };
const WEEKS = {
  '2027-06-01': 'June 1 to 4', '2027-06-07': 'June 7 to 11', '2027-06-14': 'June 14 to 18', '2027-06-21': 'June 21 to 25',
  '2027-06-28': 'June 28 to July 2', '2027-07-05': 'July 5 to 9', '2027-07-12': 'July 12 to 16', '2027-07-19': 'July 19 to 23',
  '2027-07-26': 'July 26 to 30', '2027-08-02': 'August 2 to 6'
};
const DAY = { full: 'Full day', half: 'Half day', either: 'Full or half day' };
const ALLOWED_HOSTS = /(^|\.)winterspringsjiujitsu\.com$|\.vercel\.app$|^localhost$|^127\.0\.0\.1$/;

function clean(v, max) {
  return String(v == null ? '' : v).replace(/\s+/g, ' ').trim().slice(0, max || 100);
}

async function ghl(method, path, body) {
  const res = await fetch(API + path, {
    method,
    headers: {
      Authorization: 'Bearer ' + process.env.GHL_TOKEN,
      Version: '2021-07-28',
      'Content-Type': 'application/json',
      Accept: 'application/json'
    },
    body: JSON.stringify(body)
  });
  let data = {};
  try { data = JSON.parse(await res.text()); } catch (e) { data = {}; }
  return { ok: res.ok, status: res.status, body: data };
}

module.exports = async function handler(req, res) {
  res.setHeader('Cache-Control', 'no-store');
  if (req.method !== 'POST') return res.status(405).json({ ok: false, error: 'method' });

  let origin = '';
  try { origin = new URL(req.headers.origin || req.headers.referer || '').hostname; } catch (e) { origin = ''; }
  if (!ALLOWED_HOSTS.test(origin)) return res.status(403).json({ ok: false, error: 'origin' });
  if (!process.env.GHL_TOKEN) return res.status(500).json({ ok: false, error: 'not_configured' });

  let b = req.body || {};
  if (typeof b === 'string') { try { b = JSON.parse(b || '{}'); } catch (e) { return res.status(400).json({ ok: false, error: 'json' }); } }
  if (clean(b.website_url_hp)) return res.status(200).json({ ok: true });

  const firstName = clean(b.firstName, 60);
  const lastName = clean(b.lastName, 60);
  const phone = clean(b.phone, 30);
  const email = clean(b.email, 120);
  const ages = clean(b.ages, 60);
  if (!firstName || !lastName || !/^\d{10,11}$/.test(phone.replace(/\D/g, '')) || !/^\S+@\S+\.\S+$/.test(email) || !ages) {
    return res.status(400).json({ ok: false, error: 'contact' });
  }
  const weeks = (Array.isArray(b.weeks) ? b.weeks : []).filter(w => WEEKS[w]).map(w => WEEKS[w]);
  const pt = b.language === 'pt-BR';

  // Only a yes is written. An empty box never takes back a yes that an existing contact gave before.
  const customFields = [];
  if (b.marketingConsent === true) customFields.push({ id: FIELDS.marketing, field_value: 'true' });
  if (b.serviceConsent === true) customFields.push({ id: FIELDS.service, field_value: 'true' });
  if (pt) customFields.push({ id: FIELDS.language, field_value: 'pt-BR' });

  // No tags and no source here: on a contact that exists already, upsert would replace both.
  const saved = await ghl('POST', '/contacts/upsert', {
    locationId: LOCATION_ID, firstName, lastName, phone, email,
    customFields: customFields.length ? customFields : undefined
  });
  const id = saved.body && saved.body.contact && saved.body.contact.id;
  if (!saved.ok || !id) return res.status(502).json({ ok: false, error: 'contact', status: saved.status });

  const note = [
    'Summer camp inquiry, winterspringsjiujitsu.com' + (pt ? ' (Portuguese page)' : ''),
    'Parent: ' + firstName + ' ' + lastName,
    'Ages: ' + ages,
    'Weeks: ' + (weeks.length ? weeks.join(', ') : 'none picked'),
    'Day: ' + (DAY[b.day] || 'not answered'),
    'Question: ' + (clean(b.notes, 1000) || 'none'),
    'Came from: ' + (clean(b.lead_source, 80) || 'Direct')
  ].join('\n');

  // The tag and the note are the inquiry. If either is missing the parent is asked to text instead.
  const [tag, noted] = await Promise.all([
    ghl('POST', '/contacts/' + id + '/tags', { tags: [TAG] }),
    ghl('POST', '/contacts/' + id + '/notes', { body: note })
  ]);
  if (!tag.ok || !noted.ok) return res.status(502).json({ ok: false, error: 'details', tag: tag.status, note: noted.status });

  // Helpful, not required: a task for Sean, and where a new contact came from.
  await Promise.all([
    ghl('POST', '/contacts/' + id + '/tasks', {
      title: 'Summer camp inquiry: ' + firstName + ' ' + lastName, body: note,
      dueDate: new Date(Date.now() + 864e5).toISOString(), completed: false, assignedTo: OWNER
    }),
    saved.body.new ? ghl('PUT', '/contacts/' + id, { source: 'Summer camp page' }) : null
  ]).catch(() => null);

  return res.status(200).json({ ok: true });
};
