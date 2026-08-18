// Google Apps Script bound to the reporting Google Sheet.
// Sends the active sheet as a PDF attachment on a time-driven trigger
// (configured for every 4 hours in the Apps Script UI -> Triggers).
//
// NOTE: this file did not exist as a standalone source file in the
// original project folder -- it only existed as a screenshot inside the
// PDF report. It is transcribed here from that screenshot for completeness
// and to make the Apps Script component reviewable as code rather than an
// image. The original recipient address (a teammate's personal Gmail
// address) has been replaced with a placeholder.

function sendSheetAsPDF() {
  // Get the active spreadsheet
  var spreadsheet = SpreadsheetApp.getActiveSpreadsheet();

  // Specify the sheet you want to send
  var sheet = spreadsheet.getSheetByName('Sheet1'); // Replace 'Sheet1' with your sheet name

  // Convert the sheet to a PDF file
  var pdf = DriveApp.getFileById(spreadsheet.getId()).getAs('application/pdf');

  // Specify the recipient email address
  var recipientEmail = 'recipient@example.com'; // Replace with the recipient's email address

  // Send the email with the PDF attachment
  MailApp.sendEmail({
    to: recipientEmail,
    subject: 'Updated lead information for Delaware region',
    body: 'Hello,\n\nPlease find the attachment with updated leads information for Delaware region (Sheet2).\n\nThank you,\nCentral Branch,\nABC ltd',
    attachments: [pdf]
  });
}
