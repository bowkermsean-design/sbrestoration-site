/**
 * SB Restoration — estimate form handler (Google Apps Script web app).
 *
 * The website's estimate form POSTs JSON here. This script emails the request,
 * with photos attached, to the Google account that owns the script, so the
 * owner's email address never appears on the website.
 *
 * The email deliberately mirrors the old FormSubmit layout ("Someone just
 * submitted your form on https://sbrestorationmi.com/" + a label/value table,
 * photos as attachments) and its sender name contains "sbrestorationmi.com",
 * because the SB Desk app finds and parses requests that way.
 *
 * Deploy: Deploy → New deployment → Web app, Execute as: Me,
 * Who has access: Anyone. The /exec URL goes into docs/index.html (FORM_ENDPOINT).
 */

var SITE = 'https://sbrestorationmi.com/';
var SUBJECT = 'New estimate request from your website';
var SENDER_NAME = 'sbrestorationmi.com website';
var MAX_PHOTOS = 6;
var MAX_TOTAL_BYTES = 9 * 1024 * 1024;
var FIELDS = ['name', 'phone', 'email', 'type', 'details'];

function doPost(e) {
  try {
    var data = JSON.parse((e && e.postData && e.postData.contents) || '{}');

    // Spam trap: the hidden field is empty for people, filled by bots.
    if (data._honey) return reply_(true);
    if (!clean_(data.name) || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(clean_(data.email))) {
      return reply_(false, 'Please include your name and a valid email.');
    }

    var rows = FIELDS.map(function (key) {
      return '<tr><td><strong>' + key + '</strong></td><td><pre>' + escape_(clean_(data[key])) + '</pre></td></tr>';
    });

    var attachments = [];
    var total = 0;
    (data.photos || []).slice(0, MAX_PHOTOS).forEach(function (photo, i) {
      if (!photo || !photo.data || !/^image\//.test(photo.type || '')) return;
      var bytes = Utilities.base64Decode(photo.data);
      if (total + bytes.length > MAX_TOTAL_BYTES) return;
      total += bytes.length;
      var name = String(photo.name || ('photo' + (i + 1) + '.jpg')).replace(/[^\w.\-]/g, '_');
      attachments.push(Utilities.newBlob(bytes, photo.type, name));
      rows.push('<tr><td><strong>photo' + (i + 1) + '</strong></td><td><pre>' + escape_(name) + '</pre></td></tr>');
    });

    var html =
      '<p>Someone just submitted your form on ' + SITE + '.</p>' +
      '<p>Here\'s what they had to say:</p>' +
      '<table><tr><th>Name</th><th>Value</th></tr>' + rows.join('') + '</table>' +
      '<p>Submitted at ' + new Date().toUTCString() + '</p>';

    MailApp.sendEmail({
      to: Session.getEffectiveUser().getEmail(),
      subject: SUBJECT,
      name: SENDER_NAME,
      replyTo: clean_(data.email),
      htmlBody: html,
      attachments: attachments
    });
    return reply_(true);
  } catch (err) {
    console.error(err);
    return reply_(false, 'Server error');
  }
}

// Lets the form owner open the /exec URL in a browser to check it's alive.
function doGet() {
  return reply_(true, 'SB Restoration form handler is running.');
}

function clean_(value) {
  return String(value == null ? '' : value).trim().slice(0, 5000);
}

function escape_(text) {
  return text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

function reply_(ok, message) {
  return ContentService.createTextOutput(JSON.stringify({ ok: ok, message: message || '' }))
    .setMimeType(ContentService.MimeType.JSON);
}
