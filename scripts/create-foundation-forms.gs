/**
 * Run ONCE under the foundation's own Google account at script.google.com.
 * Creates UNPUBLISHED Google Forms, not public response spreadsheets.
 * Review fields, privacy notice and responder permissions before publishing.
 * No triggers, emails, payments or public data stores are created.
 */
function createFoundationForms() {
  const lock = LockService.getScriptLock();
  lock.waitLock(30000);
  try {
    const props = PropertiesService.getScriptProperties();
    const specs = [
      {key:'volunteer_form',title:'Pratibha Foundation — Volunteer application',
       questions:[
         ['text','Full name',true],['paragraph','Address',false],
         ['phone','Phone number',true],['text','Qualification',true],
         ['text','Current organisation (if applicable)',false],
         ['days','Available days',true],['paragraph','Skills and interests',true]
       ]},
      {key:'internship_form',title:'Pratibha Foundation — Internship application',
       questions:[
         ['text','Full name',true],['paragraph','Address',false],
         ['phone','Phone number',true],['text','Qualification',true],
         ['text','University / institution',true],['text','Duration of internship',true],
         ['date','Preferred starting date',true]
       ]},
      {key:'contact_form',title:'Pratibha Foundation — Contact enquiry',
       questions:[
         ['text','Full name',true],['email','Email address',true],
         ['phone','Phone number',false],['paragraph','Your enquiry',true]
       ]}
    ];
    const results={};
    for(const spec of specs) {
      const stored=props.getProperty(spec.key);
      if(stored) {
        const record=JSON.parse(stored);
        if(!record.ready) throw new Error('Incomplete draft for '+spec.key+
          '. Inspect its editor in Drive before clearing this script property: '+record.id);
        const existing=FormApp.openById(record.id);
        results[spec.key]={editor:existing.getEditUrl(),responder:existing.getPublishedUrl()};
        continue;
      }
      const form=FormApp.create(spec.title,false);
      props.setProperty(spec.key,JSON.stringify({id:form.getId(),ready:false}));
      form.setDescription('Use this form to request information or apply to take part in the foundation’s activities. Provide only details needed to handle your request. Do not include Aadhaar, PAN, bank details, identity documents or medical records. For questions about your information, email foundation.pratibha@gmail.com.');
      form.setCollectEmail(false);
      form.setLimitOneResponsePerUser(false);
      form.setAllowResponseEdits(false);
      form.setPublishingSummary(false);
      form.setShowLinkToRespondAgain(false);
      form.setConfirmationMessage('Thank you. Your response has been received. The foundation can use the contact details you provided to follow up.');
      for(const [kind,title,required] of spec.questions) {
        let item;
        if(kind==='paragraph') item=form.addParagraphTextItem();
        else if(kind==='days') item=form.addCheckboxItem().setChoiceValues(['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']);
        else if(kind==='date') item=form.addDateItem().setIncludesYear(true);
        else {
          item=form.addTextItem();
          if(kind==='email') item.setValidation(FormApp.createTextValidation().requireTextIsEmail().setHelpText('Enter a valid email address.').build());
          if(kind==='phone') item.setValidation(FormApp.createTextValidation().requireTextMatchesPattern('^[+0-9 ()-]{7,20}$').setHelpText('Enter a phone number including the country code if needed.').build());
        }
        item.setTitle(title).setRequired(required);
      }
      props.setProperty(spec.key,JSON.stringify({id:form.getId(),ready:true}));
      results[spec.key]={editor:form.getEditUrl(),responder:form.getPublishedUrl()};
    }
    // Only setup URLs are logged. Never log applicant data.
    console.log(JSON.stringify(results,null,2));
    return results;
  } finally {
    lock.releaseLock();
  }
}
