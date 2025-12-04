"""
ICH E2B(R3) XML Generator for FDA Adverse Event Reports
Generates compliant XML from structured case data dictionaries
"""

from datetime import datetime
from typing import List, Dict, Any, Optional
import xml.etree.ElementTree as ET
import xml.dom.minidom as minidom
import uuid
import json
import argparse


class ICHE2BGenerator:
    """Generates ICH E2B(R3) compliant XML for adverse event reports"""
    
    # Namespaces
    NS = "urn:hl7-org:v3"
    XSI_NS = "http://www.w3.org/2001/XMLSchema-instance"
    
    # Code system OIDs
    OID_MESSAGE_ID = "2.16.840.1.113883.3.989.2.1.3.1"
    OID_BATCH_ID = "2.16.840.1.113883.3.989.2.1.3.22"
    OID_NDC = "2.16.840.1.113883.6.69"
    OID_MEDDRA = "2.16.840.1.113883.6.163"
    OID_ISO_COUNTRY = "1.0.3166.1.2.2"
    
    def __init__(self):
        ET.register_namespace('', self.NS)
        ET.register_namespace('xsi', self.XSI_NS)
    
    def generate_batch_xml(self, cases: List[Dict[str, Any]], 
                          batch_config: Dict[str, Any]) -> str:
        """
        Generate complete batch XML with multiple cases
        
        Args:
            cases: List of case dictionaries
            batch_config: Batch-level configuration
            
        Returns:
            XML string
        """
        root = self._create_batch_root(batch_config)
        
        for case in cases:
            message = self._create_message(case)
            root.append(message)
        
        # Add batch receiver/sender
        self._add_batch_receiver(root, batch_config)
        self._add_batch_sender(root, batch_config)
        
        return self._prettify_xml(root)
    
    def _create_batch_root(self, config: Dict[str, Any]) -> ET.Element:
        """Create root MCCI_IN200100UV01 element"""
        attrs = {
            f'{{{self.XSI_NS}}}schemaLocation': 
                'urn:hl7-org:v3 https://www.accessdata.fda.gov/icsr/schema/cvm/schemas/vich/multicacheschemas/MCCI_IN200100UV01.xsd',
            'ITSVersion': 'XML_1.0'
        }
        root = ET.Element(f'{{{self.NS}}}MCCI_IN200100UV01', attrib=attrs)
       
        # Batch ID
        batch_id = ET.SubElement(root, 'id')
        batch_id.set('extension', config.get('batch_id', self._generate_id()))
        batch_id.set('root', self.OID_BATCH_ID)
        
        # Creation time
        creation_time = ET.SubElement(root, 'creationTime')
        creation_time.set('value', self._format_datetime(config.get('creation_time')))
        
        # Response mode and interaction
        ET.SubElement(root, 'responseModeCode', code='D')
        interaction = ET.SubElement(root, 'interactionId')
        interaction.set('extension', 'MCCI_IN200100UV01')
        interaction.set('root', '2.16.840.1.113883.1.6')
        
        # Name
        name = ET.SubElement(root, 'name')
        name.set('code', '1')
        name.set('displayName', 'ichicsr')
        name.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.1')
        
        return root
    
    def _create_message(self, case: Dict[str, Any]) -> ET.Element:
        """Create PORR_IN049016UV message element for a single case"""
        msg = ET.Element('PORR_IN049016UV')
        
        # Message ID
        msg_id = ET.SubElement(msg, 'id')
        msg_id.set('extension', case.get('message_id', self._generate_id()))
        msg_id.set('root', self.OID_MESSAGE_ID)
        
        # Creation time
        creation_time = ET.SubElement(msg, 'creationTime')
        creation_time.set('value', self._format_datetime(case.get('creation_time')))
        
        # Interaction ID
        interaction = ET.SubElement(msg, 'interactionId')
        interaction.set('extension', 'PORR_IN049016UV')
        interaction.set('root', '2.16.840.1.113883.1.6')
        
        # Processing codes
        ET.SubElement(msg, 'processingCode', code='P')
        ET.SubElement(msg, 'processingModeCode', code='I')
        ET.SubElement(msg, 'acceptAckCode', code='AL')
        
        # Receiver
        self._add_message_receiver(msg, case)
        
        # Sender
        self._add_message_sender(msg, case)
        
        # Control Act Process (main content)
        control_act = self._create_control_act(case)
        msg.append(control_act)
        
        return msg
    
    def _create_control_act(self, case: Dict[str, Any]) -> ET.Element:
        """Create controlActProcess with investigation event"""
        control = ET.Element('controlActProcess')
        control.set('classCode', 'CACT')
        control.set('moodCode', 'EVN')
        
        # Code
        code = ET.SubElement(control, 'code')
        code.set('code', 'PORR_TE049016UV')
        code.set('codeSystem', '2.16.840.1.113883.1.18')
        
        # Effective time
        eff_time = ET.SubElement(control, 'effectiveTime')
        eff_time.set('value', self._format_datetime(case.get('creation_time')))
        
        # Subject (investigation event)
        subject = ET.SubElement(control, 'subject')
        subject.set('typeCode', 'SUBJ')
        
        investigation = self._create_investigation_event(case)
        subject.append(investigation)
        
        return control
    
    def _create_investigation_event(self, case: Dict[str, Any]) -> ET.Element:
        """Create investigationEvent with patient and adverse event data"""
        inv = ET.Element('investigationEvent')
        inv.set('classCode', 'INVSTG')
        inv.set('moodCode', 'EVN')
        
        # Case identifiers
        case_id = ET.SubElement(inv, 'id')
        case_id.set('extension', case['case_safety_id'])
        case_id.set('root', '2.16.840.1.113883.3.989.2.1.3.1')
        
        worldwide_id = ET.SubElement(inv, 'id')
        worldwide_id.set('extension', case['worldwide_unique_id'])
        worldwide_id.set('root', '2.16.840.1.113883.3.989.2.1.3.2')
        
        # Code
        code = ET.SubElement(inv, 'code')
        code.set('code', 'PAT_ADV_EVNT')
        code.set('codeSystem', '2.16.840.1.113883.5.4')
        
        # Narrative
        narrative = ET.SubElement(inv, 'text')
        narrative.text = case.get('narrative', 'Case Narrative')
        
        # Status
        ET.SubElement(inv, 'statusCode', code='active')
        
        # Effective time
        eff_time = ET.SubElement(inv, 'effectiveTime')
        low = ET.SubElement(eff_time, 'low')
        low.set('value', self._format_datetime(case.get('first_received_date')))
        
        # Availability time
        avail_time = ET.SubElement(inv, 'availabilityTime')
        avail_time.set('value', self._format_datetime(case.get('most_recent_info_date')))
        
        # Component: Adverse Event Assessment
        component = ET.SubElement(inv, 'component')
        component.set('typeCode', 'COMP')
        
        ae_assessment = self._create_adverse_event_assessment(case)
        component.append(ae_assessment)
        
        # Additional components for metadata
        self._add_report_metadata(inv, case)
        
        # Related investigation (sender type)
        self._add_related_investigation(inv, case)
        
        # Primary source reporter
        self._add_primary_source(inv, case)
        
        # Sender information
        self._add_sender_info(inv, case)
        
        # Report characteristics
        self._add_report_characteristics(inv, case)
        
        return inv
    
    def _create_adverse_event_assessment(self, case: Dict[str, Any]) -> ET.Element:
        """Create adverseEventAssessment with patient and drug data"""
        ae = ET.Element('adverseEventAssessment')
        ae.set('classCode', 'INVSTG')
        ae.set('moodCode', 'EVN')
        
        # Subject: Primary Role (Patient)
        subject = ET.SubElement(ae, 'subject1')
        subject.set('typeCode', 'SBJ')
        
        primary_role = self._create_patient_role(case['patient'])
        subject.append(primary_role)
        
        # Components: Drug characterizations
        for drug in case.get('drugs', []):
            comp = ET.SubElement(ae, 'component')
            comp.set('typeCode', 'COMP')
            
            causality = self._create_causality_assessment(drug)
            comp.append(causality)
        
        # Components: Drug-reaction causality assessments
        for assessment in case.get('causality_assessments', []):
            comp = ET.SubElement(ae, 'component')
            comp.set('typeCode', 'COMP')
            
            drug_causality = self._create_drug_causality(assessment)
            comp.append(drug_causality)
        
        # Component: Comments
        if case.get('reporter_comments'):
            comp = ET.SubElement(ae, 'component1')
            comp.set('typeCode', 'COMP')
            comment = self._create_comment(case['reporter_comments'], 'sourceReporter')
            comp.append(comment)
        
        if case.get('sender_comments'):
            comp = ET.SubElement(ae, 'component1')
            comp.set('typeCode', 'COMP')
            comment = self._create_comment(case['sender_comments'], 'sender')
            comp.append(comment)
        
        return ae
    
    def _create_patient_role(self, patient: Dict[str, Any]) -> ET.Element:
        """Create primaryRole element with patient demographics"""
        role = ET.Element('primaryRole')
        role.set('classCode', 'INVSBJ')
        
        # Player: Patient demographics
        player = ET.SubElement(role, 'player1')
        player.set('classCode', 'PSN')
        player.set('determinerCode', 'INSTANCE')
        
        # Name
        name = ET.SubElement(player, 'name')
        name.text = patient.get('initials', 'UNK')
        
        # Gender
        gender = ET.SubElement(player, 'administrativeGenderCode')
        gender.set('code', str(patient.get('gender_code', '0')))
        gender.set('displayName', patient.get('gender', 'Unknown'))
        gender.set('codeSystem', '1.0.5218')
        
        # Birth date
        if patient.get('birth_date'):
            birth = ET.SubElement(player, 'birthTime')
            birth.set('value', patient['birth_date'].replace('-', ''))
        
        # Subject: Age at onset
        if patient.get('age_at_onset'):
            self._add_patient_age(role, patient)
        
        # Subject: Age group
        if patient.get('age_group'):
            self._add_age_group(role, patient)
        
        # Subject: Race(s)
        for race in patient.get('races', []):
            self._add_race(role, race)
        
        # Subject: Ethnicity
        if patient.get('ethnicity'):
            self._add_ethnicity(role, patient['ethnicity'])
        
        # Subject: Medical history
        self._add_medical_history(role, patient.get('medical_history', 'None'))
        
        # Subject: Drug history
        if patient.get('drug_history'):
            self._add_drug_history(role, patient['drug_history'])
        
        # Subject: Reactions
        for reaction in patient.get('reactions', []):
            self._add_reaction(role, reaction)
        
        # Subject: Drug information
        self._add_drug_organizer(role, patient.get('drugs', []))
        
        return role
    
    def _add_patient_age(self, role: ET.Element, patient: Dict[str, Any]):
        """Add patient age observation"""
        subject = ET.SubElement(role, 'subjectOf2')
        subject.set('typeCode', 'SBJ')
        
        obs = ET.SubElement(subject, 'observation')
        obs.set('classCode', 'OBS')
        obs.set('moodCode', 'EVN')
        
        code = ET.SubElement(obs, 'code')
        code.set('code', '3')
        code.set('displayName', 'age')
        code.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.19')
        
        value = ET.SubElement(obs, 'value')
        value.set(f'{{{self.XSI_NS}}}type', 'PQ')
        value.set('value', str(patient['age_at_onset']['value']))
        value.set('unit', patient['age_at_onset']['unit'])
    
    def _add_age_group(self, role: ET.Element, patient: Dict[str, Any]):
        """Add patient age group observation"""
        subject = ET.SubElement(role, 'subjectOf2')
        subject.set('typeCode', 'SBJ')
        
        obs = ET.SubElement(subject, 'observation')
        obs.set('classCode', 'OBS')
        obs.set('moodCode', 'EVN')
        
        code = ET.SubElement(obs, 'code')
        code.set('code', '4')
        code.set('displayName', 'Age Group')
        code.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.19')
        
        value = ET.SubElement(obs, 'value')
        value.set(f'{{{self.XSI_NS}}}type', 'CE')
        value.set('code', patient['age_group']['code'])
        value.set('displayName', patient['age_group']['display'])
        value.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.9')
    
    def _add_race(self, role: ET.Element, race: Dict[str, Any]):
        """Add patient race observation"""
        subject = ET.SubElement(role, 'subjectOf2')
        subject.set('typeCode', 'SBJ')
        
        obs = ET.SubElement(subject, 'observation')
        obs.set('classCode', 'OBS')
        obs.set('moodCode', 'EVN')
        
        code = ET.SubElement(obs, 'code')
        code.set('code', 'C17049')
        code.set('displayName', 'Race')
        code.set('codeSystem', '2.16.840.1.113883.3.26.1.1')
        
        value = ET.SubElement(obs, 'value')
        value.set(f'{{{self.XSI_NS}}}type', 'CE')
        value.set('code', race['code'])
        value.set('displayName', race['display'])
        value.set('codeSystem', '2.16.840.1.113883.3.26.1.1')
    
    def _add_ethnicity(self, role: ET.Element, ethnicity: Dict[str, Any]):
        """Add patient ethnicity observation"""
        subject = ET.SubElement(role, 'subjectOf2')
        subject.set('typeCode', 'SBJ')
        
        obs = ET.SubElement(subject, 'observation')
        obs.set('classCode', 'OBS')
        obs.set('moodCode', 'EVN')
        
        code = ET.SubElement(obs, 'code')
        code.set('code', 'C16564')
        code.set('displayName', 'Ethnic Group')
        code.set('codeSystem', '2.16.840.1.113883.3.26.1.1')
        
        value = ET.SubElement(obs, 'value')
        value.set(f'{{{self.XSI_NS}}}type', 'CE')
        value.set('code', ethnicity['code'])
        value.set('displayName', ethnicity['display'])
        value.set('codeSystem', '2.16.840.1.113883.3.26.1.1')
    
    def _add_medical_history(self, role: ET.Element, history: str):
        """Add medical history organizer"""
        subject = ET.SubElement(role, 'subjectOf2')
        subject.set('typeCode', 'SBJ')
        
        organizer = ET.SubElement(subject, 'organizer')
        organizer.set('classCode', 'CATEGORY')
        organizer.set('moodCode', 'EVN')
        
        code = ET.SubElement(organizer, 'code')
        code.set('code', '1')
        code.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.20')
        code.set('displayName', 'relevantMedicalHistoryAndConcurrentConditions')
        
        comp = ET.SubElement(organizer, 'component')
        comp.set('typeCode', 'COMP')
        
        obs = ET.SubElement(comp, 'observation')
        obs.set('classCode', 'OBS')
        obs.set('moodCode', 'EVN')
        
        obs_code = ET.SubElement(obs, 'code')
        obs_code.set('code', '18')
        obs_code.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.19')
        obs_code.set('displayName', 'historyAndConcurrentConditionText')
        
        value = ET.SubElement(obs, 'value')
        value.set(f'{{{self.XSI_NS}}}type', 'ED')
        value.text = history
    
    def _add_drug_history(self, role: ET.Element, drug_history: List[Dict[str, Any]]):
        """Add drug history organizer"""
        subject = ET.SubElement(role, 'subjectOf2')
        subject.set('typeCode', 'SBJ')
        
        organizer = ET.SubElement(subject, 'organizer')
        organizer.set('classCode', 'CATEGORY')
        organizer.set('moodCode', 'EVN')
        
        code = ET.SubElement(organizer, 'code')
        code.set('code', '2')
        code.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.20')
        code.set('displayName', 'drugHistory')
        
        for drug in drug_history:
            comp = ET.SubElement(organizer, 'component')
            comp.set('typeCode', 'COMP')
            
            subst_admin = ET.SubElement(comp, 'substanceAdministration')
            subst_admin.set('classCode', 'SBADM')
            subst_admin.set('moodCode', 'EVN')
            
            consumable = ET.SubElement(subst_admin, 'consumable')
            consumable.set('typeCode', 'CSM')
            
            instance = ET.SubElement(consumable, 'instanceOfKind')
            instance.set('classCode', 'INST')
            
            kind = ET.SubElement(instance, 'kindOfProduct')
            kind.set('classCode', 'MMAT')
            kind.set('determinerCode', 'KIND')
            
            if drug.get('ndc_code'):
                drug_code = ET.SubElement(kind, 'code')
                drug_code.set('code', drug['ndc_code'])
                drug_code.set('codeSystem', self.OID_NDC)
            
            name = ET.SubElement(kind, 'name')
            name.text = drug['name']
    
    def _add_reaction(self, role: ET.Element, reaction: Dict[str, Any]):
        """Add reaction observation"""
        subject = ET.SubElement(role, 'subjectOf2')
        subject.set('typeCode', 'SBJ')
        
        obs = ET.SubElement(subject, 'observation')
        obs.set('classCode', 'OBS')
        obs.set('moodCode', 'EVN')
        
        obs_id = ET.SubElement(obs, 'id')
        obs_id.set('root', reaction.get('id', str(uuid.uuid4())))
        
        code = ET.SubElement(obs, 'code')
        code.set('code', '29')
        code.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.19')
        code.set('displayName', 'reaction')
        
        # Effective time
        if reaction.get('start_date'):
            eff_time = ET.SubElement(obs, 'effectiveTime')
            eff_time.set(f'{{{self.XSI_NS}}}type', 'IVL_TS')
            low = ET.SubElement(eff_time, 'low')
            low.set('value', reaction['start_date'].replace('-', ''))
        
        # MedDRA code
        value = ET.SubElement(obs, 'value')
        value.set(f'{{{self.XSI_NS}}}type', 'CE')
        value.set('code', reaction['meddra_code'])
        value.set('codeSystem', self.OID_MEDDRA)
        value.set('codeSystemVersion', reaction.get('meddra_version', '25.0'))
        
        # Country where occurred
        if reaction.get('country'):
            location = ET.SubElement(obs, 'location')
            location.set('typeCode', 'LOC')
            
            located = ET.SubElement(location, 'locatedEntity')
            located.set('classCode', 'LOCE')
            
            place = ET.SubElement(located, 'locatedPlace')
            place.set('determinerCode', 'INSTANCE')
            place.set('classCode', 'COUNTRY')
            
            country_code = ET.SubElement(place, 'code')
            country_code.set('code', reaction['country'])
            country_code.set('codeSystem', self.OID_ISO_COUNTRY)
        
        # Reaction as reported (translation)
        if reaction.get('reported_term'):
            self._add_reaction_translation(obs, reaction['reported_term'])
        
        # Term highlighted
        if reaction.get('term_highlighted'):
            self._add_term_highlighted(obs, reaction['term_highlighted'])
        
        # Seriousness criteria
        self._add_seriousness_criteria(obs, reaction.get('seriousness', {}))
        
        # Outcome
        if reaction.get('outcome'):
            self._add_outcome(obs, reaction['outcome'])
    
    def _add_reaction_translation(self, obs: ET.Element, reported_term: str):
        """Add reaction as reported for translation"""
        rel = ET.SubElement(obs, 'outboundRelationship2')
        rel.set('typeCode', 'PERT')
        
        trans_obs = ET.SubElement(rel, 'observation')
        trans_obs.set('classCode', 'OBS')
        trans_obs.set('moodCode', 'EVN')
        
        code = ET.SubElement(trans_obs, 'code')
        code.set('code', '30')
        code.set('codeSystemVersion', '1.1')
        code.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.19')
        code.set('displayName', 'reactionForTranslation')
        
        value = ET.SubElement(trans_obs, 'value')
        value.set(f'{{{self.XSI_NS}}}type', 'ED')
        value.text = reported_term
    
    def _add_term_highlighted(self, obs: ET.Element, highlighted: str):
        """Add term highlighted by reporter"""
        rel = ET.SubElement(obs, 'outboundRelationship2')
        rel.set('typeCode', 'PERT')
        
        high_obs = ET.SubElement(rel, 'observation')
        high_obs.set('classCode', 'OBS')
        high_obs.set('moodCode', 'EVN')
        
        code = ET.SubElement(high_obs, 'code')
        code.set('code', '37')
        code.set('codeSystemVersion', '1.1')
        code.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.19')
        code.set('displayName', 'termHighlightedByReporter')
        
        value = ET.SubElement(high_obs, 'value')
        value.set('code', highlighted)
        value.set('codeSystemVersion', '1.0')
        value.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.10')
        value.set(f'{{{self.XSI_NS}}}type', 'CE')
    
    def _add_seriousness_criteria(self, obs: ET.Element, seriousness: Dict[str, Any]):
        """Add seriousness criteria observations"""
        criteria = [
            ('34', 'resultsInDeath', seriousness.get('death')),
            ('21', 'isLifeThreatening', seriousness.get('life_threatening')),
            ('33', 'requiresInpatientHospitalization', seriousness.get('hospitalization')),
            ('35', 'resultsInPersistentOrSignificantDisability', seriousness.get('disability')),
            ('12', 'congenitalAnomalyBirthDefect', seriousness.get('congenital_anomaly')),
            ('26', 'otherMedicallyImportantCondition', seriousness.get('other_important')),
        ]
        
        for code_val, display, value in criteria:
            rel = ET.SubElement(obs, 'outboundRelationship2')
            rel.set('typeCode', 'PERT')
            
            crit_obs = ET.SubElement(rel, 'observation')
            crit_obs.set('classCode', 'OBS')
            crit_obs.set('moodCode', 'EVN')
            
            code = ET.SubElement(crit_obs, 'code')
            code.set('code', code_val)
            code.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.19')
            code.set('displayName', display)
            
            val_elem = ET.SubElement(crit_obs, 'value')
            val_elem.set(f'{{{self.XSI_NS}}}type', 'BL')
            
            if value is None:
                val_elem.set('nullFlavor', 'NI')
            else:
                val_elem.set('value', 'true' if value else 'false')
    
    def _add_outcome(self, obs: ET.Element, outcome: Dict[str, Any]):
        """Add outcome observation"""
        rel = ET.SubElement(obs, 'outboundRelationship2')
        rel.set('typeCode', 'PERT')
        
        out_obs = ET.SubElement(rel, 'observation')
        out_obs.set('classCode', 'OBS')
        out_obs.set('moodCode', 'EVN')
        
        code = ET.SubElement(out_obs, 'code')
        code.set('code', '27')
        code.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.19')
        code.set('displayName', 'outcome')
        
        value = ET.SubElement(out_obs, 'value')
        value.set(f'{{{self.XSI_NS}}}type', 'CE')
        value.set('code', outcome['code'])
        value.set('displayName', outcome['display'])
        value.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.11')
    
    def _add_drug_organizer(self, role: ET.Element, drugs: List[Dict[str, Any]]):
        """Add drug information organizer"""
        subject = ET.SubElement(role, 'subjectOf2')
        subject.set('typeCode', 'SBJ')
        
        organizer = ET.SubElement(subject, 'organizer')
        organizer.set('classCode', 'CATEGORY')
        organizer.set('moodCode', 'EVN')
        
        code = ET.SubElement(organizer, 'code')
        code.set('code', '4')
        code.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.20')
        code.set('displayName', 'drugInformation')
        
        for drug in drugs:
            comp = ET.SubElement(organizer, 'component')
            comp.set('typeCode', 'COMP')
            
            subst_admin = self._create_drug_substance_admin(drug)
            comp.append(subst_admin)
    
    def _create_drug_substance_admin(self, drug: Dict[str, Any]) -> ET.Element:
        """Create substanceAdministration for a drug"""
        admin = ET.Element('substanceAdministration')
        admin.set('classCode', 'SBADM')
        admin.set('moodCode', 'EVN')
        
        # Drug ID
        drug_id = ET.SubElement(admin, 'id')
        drug_id.set('root', drug.get('id', str(uuid.uuid4())))
        
        # Consumable
        consumable = ET.SubElement(admin, 'consumable')
        consumable.set('typeCode', 'CSM')
        
        instance = ET.SubElement(consumable, 'instanceOfKind')
        instance.set('classCode', 'INST')
        
        kind = ET.SubElement(instance, 'kindOfProduct')
        kind.set('classCode', 'MMAT')
        kind.set('determinerCode', 'KIND')
        
        # NDC code
        if drug.get('ndc_code'):
            code = ET.SubElement(kind, 'code')
            code.set('code', drug['ndc_code'])
            code.set('codeSystem', self.OID_NDC)
            if drug.get('ndc_version'):
                code.set('codeSystemVersion', drug['ndc_version'])
        
        # Drug name
        name = ET.SubElement(kind, 'name')
        name.text = drug['name']
        
        # Manufacturing info
        if drug.get('authorization'):
            manuf = ET.SubElement(kind, 'asManufacturedProduct')
            manuf.set('classCode', 'MANU')
            self._add_authorization(manuf, drug['authorization'])
        
        # Ingredients
        for ingredient in drug.get('ingredients', []):
            ing = ET.SubElement(kind, 'ingredient')
            ing.set('classCode', 'ACTI')
            
            ing_subst = ET.SubElement(ing, 'ingredientSubstance')
            ing_subst.set('classCode', 'MMAT')
            ing_subst.set('determinerCode', 'KIND')
            
            ing_name = ET.SubElement(ing_subst, 'name')
            ing_name.text = ingredient
        
        # Dosage information (outbound relationship)
        if drug.get('dosage'):
            self._add_dosage_info(admin, drug['dosage'])
        
        # Indication
        if drug.get('indication'):
            self._add_indication(admin, drug['indication'])
        
        # Action taken
        if drug.get('action_taken'):
            self._add_action_taken(admin, drug['action_taken'])
        
        return admin
    
    def _add_authorization(self, manuf: ET.Element, auth: Dict[str, Any]):
        """Add authorization/approval information"""
        subject = ET.SubElement(manuf, 'subjectOf')
        subject.set('typeCode', 'SBJ')
        
        approval = ET.SubElement(subject, 'approval')
        approval.set('classCode', 'CNTRCT')
        approval.set('moodCode', 'EVN')
        
        # Authorization number
        if auth.get('number'):
            auth_id = ET.SubElement(approval, 'id')
            auth_id.set('extension', auth['number'])
            auth_id.set('root', '2.16.840.1.113883.3.989.2.1.3.4')
        
        # Holder
        if auth.get('holder'):
            holder = ET.SubElement(approval, 'holder')
            holder.set('typeCode', 'HLD')
            
            role = ET.SubElement(holder, 'role')
            role.set('classCode', 'HLD')
            
            org = ET.SubElement(role, 'playingOrganization')
            org.set('classCode', 'ORG')
            org.set('determinerCode', 'INSTANCE')
            
            holder_name = ET.SubElement(org, 'name')
            holder_name.text = auth['holder']
        
        # Country of authorization
        if auth.get('country'):
            author = ET.SubElement(approval, 'author')
            author.set('typeCode', 'AUT')
            
            terr_auth = ET.SubElement(author, 'territorialAuthority')
            terr_auth.set('classCode', 'TERR')
            
            territory = ET.SubElement(terr_auth, 'territory')
            territory.set('classCode', 'NAT')
            territory.set('determinerCode', 'INSTANCE')
            
            country_code = ET.SubElement(territory, 'code')
            country_code.set('code', auth['country'])
            country_code.set('codeSystem', self.OID_ISO_COUNTRY)
    
    def _add_dosage_info(self, admin: ET.Element, dosage: Dict[str, Any]):
        """Add dosage administration details"""
        rel = ET.SubElement(admin, 'outboundRelationship2')
        rel.set('typeCode', 'COMP')
        
        dose_admin = ET.SubElement(rel, 'substanceAdministration')
        dose_admin.set('classCode', 'SBADM')
        dose_admin.set('moodCode', 'EVN')
        
        # Effective time
        eff_time = ET.SubElement(dose_admin, 'effectiveTime')
        eff_time.set('nullFlavor', 'ASKU')
        
        # Route of administration
        if dosage.get('route'):
            route = ET.SubElement(dose_admin, 'routeCode')
            route.set('code', dosage['route']['code'])
            route.set('displayName', dosage['route']['display'])
            route.set('codeSystem', '0.4.0.127.0.16.1.1.2.6')
            
            orig_text = ET.SubElement(route, 'originalText')
            orig_text.text = dosage['route'].get('text', dosage['route']['display'])
        
        # Consumable with lot number and form
        consumable = ET.SubElement(dose_admin, 'consumable')
        consumable.set('typeCode', 'CSM')
        
        instance = ET.SubElement(consumable, 'instanceOfKind')
        instance.set('classCode', 'INST')
        
        # Product instance (lot number)
        prod_inst = ET.SubElement(instance, 'productInstanceInstance')
        prod_inst.set('determinerCode', 'INSTANCE')
        prod_inst.set('classCode', 'MMAT')
        
        lot = ET.SubElement(prod_inst, 'lotNumberText')
        lot.text = dosage.get('lot_number', 'UNKNOWN')
        
        # Kind of product (pharmaceutical form)
        kind = ET.SubElement(instance, 'kindOfProduct')
        kind.set('determinerCode', 'KIND')
        kind.set('classCode', 'MMAT')
        
        if dosage.get('form'):
            form = ET.SubElement(kind, 'formCode')
            form.set('codeSystem', '0.4.0.127.0.16.1.1.2.1')
    
    def _add_indication(self, admin: ET.Element, indication: Dict[str, Any]):
        """Add indication for use"""
        rel = ET.SubElement(admin, 'inboundRelationship')
        rel.set('typeCode', 'RSON')
        
        obs = ET.SubElement(rel, 'observation')
        obs.set('classCode', 'OBS')
        obs.set('moodCode', 'EVN')
        
        code = ET.SubElement(obs, 'code')
        code.set('code', '19')
        code.set('codeSystemVersion', '1.1')
        code.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.19')
        code.set('displayName', 'indication')
        
        value = ET.SubElement(obs, 'value')
        value.set('codeSystem', self.OID_MEDDRA)
        value.set(f'{{{self.XSI_NS}}}type', 'CE')
        
        orig_text = ET.SubElement(value, 'originalText')
        orig_text.text = indication['text']
        
        # Performer
        perf = ET.SubElement(obs, 'performer')
        perf.set('typeCode', 'PRF')
        
        assigned = ET.SubElement(perf, 'assignedEntity')
        assigned.set('classCode', 'ASSIGNED')
        
        perf_code = ET.SubElement(assigned, 'code')
        perf_code.set('code', '3')
        perf_code.set('codeSystemVersion', '1.0')
        perf_code.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.21')
        perf_code.set('displayName', 'sourceReporter')
    
    def _add_action_taken(self, admin: ET.Element, action_code: str):
        """Add action taken with drug"""
        rel = ET.SubElement(admin, 'inboundRelationship')
        rel.set('typeCode', 'CAUS')
        
        act = ET.SubElement(rel, 'act')
        act.set('classCode', 'ACT')
        act.set('moodCode', 'EVN')
        
        code = ET.SubElement(act, 'code')
        code.set('code', action_code)
        code.set('codeSystemVersion', '1.0')
        code.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.15')
    
    def _create_causality_assessment(self, drug: Dict[str, Any]) -> ET.Element:
        """Create causality assessment for drug characterization"""
        causality = ET.Element('causalityAssessment')
        causality.set('classCode', 'OBS')
        causality.set('moodCode', 'EVN')
        
        code = ET.SubElement(causality, 'code')
        code.set('code', '20')
        code.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.19')
        code.set('displayName', 'interventionCharacterization')
        
        value = ET.SubElement(causality, 'value')
        value.set(f'{{{self.XSI_NS}}}type', 'CE')
        value.set('code', drug['characterization']['code'])
        value.set('displayName', drug['characterization']['display'])
        value.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.13')
        
        # Subject reference to drug
        subject = ET.SubElement(causality, 'subject2')
        subject.set('typeCode', 'SUBJ')
        
        prod_ref = ET.SubElement(subject, 'productUseReference')
        prod_ref.set('classCode', 'SBADM')
        prod_ref.set('moodCode', 'EVN')
        
        ref_id = ET.SubElement(prod_ref, 'id')
        ref_id.set('root', drug['id'])
        
        return causality
    
    def _create_drug_causality(self, assessment: Dict[str, Any]) -> ET.Element:
        """Create drug-reaction causality assessment"""
        causality = ET.Element('causalityAssessment')
        causality.set('classCode', 'OBS')
        causality.set('moodCode', 'EVN')
        
        code = ET.SubElement(causality, 'code')
        code.set('code', '39')
        code.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.19')
        code.set('displayName', 'causality')
        
        # Result
        value = ET.SubElement(causality, 'value')
        value.set(f'{{{self.XSI_NS}}}type', 'ST')
        value.text = assessment['result']
        
        # Method
        method = ET.SubElement(causality, 'methodCode')
        method_text = ET.SubElement(method, 'originalText')
        method_text.text = assessment.get('method', 'Global Introspection')
        
        # Author (source)
        author = ET.SubElement(causality, 'author')
        author.set('typeCode', 'AUT')
        
        assigned = ET.SubElement(author, 'assignedEntity')
        assigned.set('classCode', 'ASSIGNED')
        
        auth_code = ET.SubElement(assigned, 'code')
        auth_text = ET.SubElement(auth_code, 'originalText')
        auth_text.text = assessment['source']
        
        # Subject1: Reaction reference
        subject1 = ET.SubElement(causality, 'subject1')
        subject1.set('typeCode', 'SUBJ')
        
        ae_ref = ET.SubElement(subject1, 'adverseEffectReference')
        ae_ref.set('classCode', 'OBS')
        ae_ref.set('moodCode', 'EVN')
        
        ae_id = ET.SubElement(ae_ref, 'id')
        ae_id.set('root', assessment['reaction_id'])
        
        # Subject2: Drug reference
        subject2 = ET.SubElement(causality, 'subject2')
        subject2.set('typeCode', 'SUBJ')
        
        prod_ref = ET.SubElement(subject2, 'productUseReference')
        prod_ref.set('classCode', 'SBADM')
        prod_ref.set('moodCode', 'EVN')
        
        prod_id = ET.SubElement(prod_ref, 'id')
        prod_id.set('root', assessment['drug_id'])
        
        return causality
    
    def _create_comment(self, text: str, author_type: str) -> ET.Element:
        """Create comment observation"""
        obs = ET.Element('observationEvent')
        obs.set('classCode', 'OBS')
        obs.set('moodCode', 'EVN')
        
        code = ET.SubElement(obs, 'code')
        code.set('code', '10')
        code.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.19')
        code.set('displayName', 'comment')
        
        value = ET.SubElement(obs, 'value')
        value.set(f'{{{self.XSI_NS}}}type', 'ED')
        value.text = text
        
        # Author
        author = ET.SubElement(obs, 'author')
        author.set('typeCode', 'AUT')
        
        assigned = ET.SubElement(author, 'assignedEntity')
        assigned.set('classCode', 'ASSIGNED')
        
        auth_code = ET.SubElement(assigned, 'code')
        if author_type == 'sender':
            auth_code.set('code', '1')
        else:
            auth_code.set('code', '3')
        auth_code.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.21')
        auth_code.set('displayName', author_type)
        
        return obs
    
    def _add_report_metadata(self, inv: ET.Element, case: Dict[str, Any]):
        """Add report metadata components"""
        # Additional documents available
        comp = ET.SubElement(inv, 'component')
        comp.set('typeCode', 'COMP')
        
        obs = ET.SubElement(comp, 'observationEvent')
        obs.set('classCode', 'OBS')
        obs.set('moodCode', 'EVN')
        
        code = ET.SubElement(obs, 'code')
        code.set('code', '1')
        code.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.19')
        code.set('displayName', 'additionalDocumentsAvailable')
        
        value = ET.SubElement(obs, 'value')
        value.set(f'{{{self.XSI_NS}}}type', 'BL')
        value.set('value', 'true' if case.get('additional_documents') else 'false')
        
        # Local criteria for expedited
        comp2 = ET.SubElement(inv, 'component')
        comp2.set('typeCode', 'COMP')
        
        obs2 = ET.SubElement(comp2, 'observationEvent')
        obs2.set('classCode', 'OBS')
        obs2.set('moodCode', 'EVN')
        
        code2 = ET.SubElement(obs2, 'code')
        code2.set('code', '23')
        code2.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.19')
        code2.set('displayName', 'localCriteriaForExpedited')
        
        value2 = ET.SubElement(obs2, 'value')
        value2.set(f'{{{self.XSI_NS}}}type', 'BL')
        value2.set('value', 'true' if case.get('expedited') else 'false')
        
        # Combination product indicator
        comp3 = ET.SubElement(inv, 'component')
        comp3.set('typeCode', 'COMP')
        
        obs3 = ET.SubElement(comp3, 'observationEvent')
        obs3.set('classCode', 'OBS')
        obs3.set('moodCode', 'EVN')
        
        code3 = ET.SubElement(obs3, 'code')
        code3.set('code', 'C156384')
        code3.set('codeSystem', '2.16.840.1.113883.3.26.1.1')
        code3.set('displayName', 'Combination Product Report Indicator')
        
        value3 = ET.SubElement(obs3, 'value')
        value3.set(f'{{{self.XSI_NS}}}type', 'BL')
        value3.set('value', 'true' if case.get('combination_product') else 'false')
    
    def _add_related_investigation(self, inv: ET.Element, case: Dict[str, Any]):
        """Add related investigation for initial report"""
        rel = ET.SubElement(inv, 'outboundRelationship')
        rel.set('typeCode', 'SPRT')
        
        related = ET.SubElement(rel, 'relatedInvestigation')
        related.set('classCode', 'INVSTG')
        related.set('moodCode', 'EVN')
        
        code = ET.SubElement(related, 'code')
        code.set('code', '1')
        code.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.22')
        code.set('displayName', 'initialReport')
        
        subject = ET.SubElement(related, 'subjectOf2')
        subject.set('typeCode', 'SUBJ')
        
        control = ET.SubElement(subject, 'controlActEvent')
        control.set('classCode', 'CACT')
        control.set('moodCode', 'EVN')
        
        author = ET.SubElement(control, 'author')
        author.set('typeCode', 'AUT')
        
        assigned = ET.SubElement(author, 'assignedEntity')
        assigned.set('classCode', 'ASSIGNED')
        
        sender_code = ET.SubElement(assigned, 'code')
        sender_code.set('code', '1')
        sender_code.set('displayName', 'regulator')
        sender_code.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.3')
    
    def _add_primary_source(self, inv: ET.Element, case: Dict[str, Any]):
        """Add primary source reporter information"""
        reporter = case.get('reporter', {})
        
        rel = ET.SubElement(inv, 'outboundRelationship')
        rel.set('typeCode', 'SPRT')
        
        priority = ET.SubElement(rel, 'priorityNumber')
        priority.set('value', '1')
        
        related = ET.SubElement(rel, 'relatedInvestigation')
        related.set('classCode', 'INVSTG')
        related.set('moodCode', 'EVN')
        
        code = ET.SubElement(related, 'code')
        code.set('code', '2')
        code.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.22')
        code.set('displayName', 'sourceReport')
        
        subject = ET.SubElement(related, 'subjectOf2')
        subject.set('typeCode', 'SUBJ')
        
        control = ET.SubElement(subject, 'controlActEvent')
        control.set('classCode', 'CACT')
        control.set('moodCode', 'EVN')
        
        author = ET.SubElement(control, 'author')
        author.set('typeCode', 'AUT')
        
        assigned = ET.SubElement(author, 'assignedEntity')
        assigned.set('classCode', 'ASSIGNED')
        
        # Address
        if reporter.get('address'):
            addr = ET.SubElement(assigned, 'addr')
            address = reporter['address']
            
            if address.get('street'):
                street = ET.SubElement(addr, 'streetAddressLine')
                street.text = address['street']
            if address.get('city'):
                city = ET.SubElement(addr, 'city')
                city.text = address['city']
            if address.get('state'):
                state = ET.SubElement(addr, 'state')
                state.text = address['state']
            if address.get('zip'):
                zip_code = ET.SubElement(addr, 'postalCode')
                zip_code.text = address['zip']
        
        # Telecom
        if reporter.get('phone'):
            telecom = ET.SubElement(assigned, 'telecom')
            telecom.set('value', f"tel:{reporter['phone']}")
        
        if reporter.get('email'):
            telecom_email = ET.SubElement(assigned, 'telecom')
            telecom_email.set('value', f"mailto:{reporter['email']}")
        
        # Person
        person = ET.SubElement(assigned, 'assignedPerson')
        person.set('classCode', 'PSN')
        person.set('determinerCode', 'INSTANCE')
        
        name = ET.SubElement(person, 'name')
        
        if reporter.get('title'):
            prefix = ET.SubElement(name, 'prefix')
            prefix.text = reporter['title']
        if reporter.get('given_name'):
            given = ET.SubElement(name, 'given')
            given.text = reporter['given_name']
        if reporter.get('family_name'):
            family = ET.SubElement(name, 'family')
            family.text = reporter['family_name']
        
        # Qualification
        if reporter.get('qualification'):
            qual = ET.SubElement(person, 'asQualifiedEntity')
            qual.set('classCode', 'QUAL')
            
            qual_code = ET.SubElement(qual, 'code')
            qual_code.set('code', reporter['qualification']['code'])
            qual_code.set('displayName', reporter['qualification']['display'])
            qual_code.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.6')
        
        # Country
        if reporter.get('country'):
            located = ET.SubElement(person, 'asLocatedEntity')
            located.set('classCode', 'LOCE')
            
            location = ET.SubElement(located, 'location')
            location.set('classCode', 'COUNTRY')
            location.set('determinerCode', 'INSTANCE')
            
            country_code = ET.SubElement(location, 'code')
            country_code.set('code', reporter['country'])
            country_code.set('codeSystem', self.OID_ISO_COUNTRY)
    
    def _add_sender_info(self, inv: ET.Element, case: Dict[str, Any]):
        """Add sender organization information"""
        sender = case.get('sender', {})
        
        subject = ET.SubElement(inv, 'subjectOf1')
        subject.set('typeCode', 'SUBJ')
        
        control = ET.SubElement(subject, 'controlActEvent')
        control.set('classCode', 'CACT')
        control.set('moodCode', 'EVN')
        
        author = ET.SubElement(control, 'author')
        author.set('typeCode', 'AUT')
        
        assigned = ET.SubElement(author, 'assignedEntity')
        assigned.set('classCode', 'ASSIGNED')
        
        # Sender type
        sender_type = ET.SubElement(assigned, 'code')
        sender_type.set('code', sender.get('type_code', '1'))
        sender_type.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.7')
        
        # Address
        if sender.get('address'):
            addr = ET.SubElement(assigned, 'addr')
            address = sender['address']
            
            if address.get('street'):
                street = ET.SubElement(addr, 'streetAddressLine')
                street.text = address['street']
            if address.get('city'):
                city = ET.SubElement(addr, 'city')
                city.text = address['city']
            if address.get('state'):
                state = ET.SubElement(addr, 'state')
                state.text = address['state']
            if address.get('zip'):
                zip_code = ET.SubElement(addr, 'postalCode')
                zip_code.text = address['zip']
        
        # Telecom
        if sender.get('phone'):
            telecom = ET.SubElement(assigned, 'telecom')
            telecom.set('value', f"tel:{sender['phone']}")
        
        if sender.get('fax'):
            telecom_fax = ET.SubElement(assigned, 'telecom')
            telecom_fax.set('value', f"fax:{sender['fax']}")
        
        if sender.get('email'):
            telecom_email = ET.SubElement(assigned, 'telecom')
            telecom_email.set('value', f"mailto:{sender['email']}")
        
        # Person
        person = ET.SubElement(assigned, 'assignedPerson')
        person.set('classCode', 'PSN')
        person.set('determinerCode', 'INSTANCE')
        
        name = ET.SubElement(person, 'name')
        
        if sender.get('title'):
            prefix = ET.SubElement(name, 'prefix')
            prefix.text = sender['title']
        if sender.get('given_name'):
            given = ET.SubElement(name, 'given')
            given.text = sender['given_name']
        if sender.get('family_name'):
            family = ET.SubElement(name, 'family')
            family.text = sender['family_name']
        
        # Country
        if sender.get('country'):
            located = ET.SubElement(person, 'asLocatedEntity')
            located.set('classCode', 'LOCE')
            
            location = ET.SubElement(located, 'location')
            location.set('classCode', 'COUNTRY')
            location.set('determinerCode', 'INSTANCE')
            
            country_code = ET.SubElement(location, 'code')
            country_code.set('code', sender['country'])
            country_code.set('codeSystem', self.OID_ISO_COUNTRY)
        
        # Organization
        org = ET.SubElement(assigned, 'representedOrganization')
        org.set('classCode', 'ORG')
        org.set('determinerCode', 'INSTANCE')
        
        if sender.get('department'):
            dept_name = ET.SubElement(org, 'name')
            dept_name.text = sender['department']
        
        # Parent organization
        if sender.get('organization'):
            org_assigned = ET.SubElement(org, 'assignedEntity')
            org_assigned.set('classCode', 'ASSIGNED')
            
            rep_org = ET.SubElement(org_assigned, 'representedOrganization')
            rep_org.set('classCode', 'ORG')
            rep_org.set('determinerCode', 'INSTANCE')
            
            org_name = ET.SubElement(rep_org, 'name')
            org_name.text = sender['organization']
    
    def _add_report_characteristics(self, inv: ET.Element, case: Dict[str, Any]):
        """Add report type and characteristics"""
        # Report type
        subject = ET.SubElement(inv, 'subjectOf2')
        subject.set('typeCode', 'SUBJ')
        
        char = ET.SubElement(subject, 'investigationCharacteristic')
        char.set('classCode', 'OBS')
        char.set('moodCode', 'EVN')
        
        code = ET.SubElement(char, 'code')
        code.set('code', '1')
        code.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.23')
        code.set('displayName', 'ICH ReportType')
        
        value = ET.SubElement(char, 'value')
        value.set(f'{{{self.XSI_NS}}}type', 'CE')
        value.set('code', case.get('report_type_code', '1'))
        value.set('displayName', case.get('report_type', 'Spontaneous report'))
        value.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.2')
        
        # Other case IDs
        subject2 = ET.SubElement(inv, 'subjectOf2')
        subject2.set('typeCode', 'SUBJ')
        
        char2 = ET.SubElement(subject2, 'investigationCharacteristic')
        char2.set('classCode', 'OBS')
        char2.set('moodCode', 'EVN')
        
        code2 = ET.SubElement(char2, 'code')
        code2.set('code', '2')
        code2.set('codeSystem', '2.16.840.1.113883.3.989.2.1.1.23')
        code2.set('displayName', 'otherCaseIds')
        
        value2 = ET.SubElement(char2, 'value')
        value2.set(f'{{{self.XSI_NS}}}type', 'BL')
        value2.set('nullFlavor', 'NI')
    
    def _add_message_receiver(self, msg: ET.Element, case: Dict[str, Any]):
        """Add message receiver"""
        receiver = ET.SubElement(msg, 'receiver')
        receiver.set('typeCode', 'RCV')
        
        device = ET.SubElement(receiver, 'device')
        device.set('classCode', 'DEV')
        device.set('determinerCode', 'INSTANCE')
        
        dev_id = ET.SubElement(device, 'id')
        dev_id.set('extension', case.get('receiver_id', 'CDER'))
        dev_id.set('root', '2.16.840.1.113883.3.989.2.1.3.12')
    
    def _add_message_sender(self, msg: ET.Element, case: Dict[str, Any]):
        """Add message sender"""
        sender = ET.SubElement(msg, 'sender')
        sender.set('typeCode', 'SND')
        
        device = ET.SubElement(sender, 'device')
        device.set('classCode', 'DEV')
        device.set('determinerCode', 'INSTANCE')
        
        dev_id = ET.SubElement(device, 'id')
        dev_id.set('extension', case.get('sender_id', '4567AB89012'))
        dev_id.set('root', '2.16.840.1.113883.3.989.2.1.3.11')
    
    def _add_batch_receiver(self, root: ET.Element, config: Dict[str, Any]):
        """Add batch receiver"""
        receiver = ET.SubElement(root, 'receiver')
        receiver.set('typeCode', 'RCV')
        
        device = ET.SubElement(receiver, 'device')
        device.set('classCode', 'DEV')
        device.set('determinerCode', 'INSTANCE')
        
        dev_id = ET.SubElement(device, 'id')
        dev_id.set('extension', config.get('batch_receiver_id', 'ZZFDA'))
        dev_id.set('root', '2.16.840.1.113883.3.989.2.1.3.14')
    
    def _add_batch_sender(self, root: ET.Element, config: Dict[str, Any]):
        """Add batch sender"""
        sender = ET.SubElement(root, 'sender')
        sender.set('typeCode', 'SND')
        
        device = ET.SubElement(sender, 'device')
        device.set('classCode', 'DEV')
        device.set('determinerCode', 'INSTANCE')
        
        dev_id = ET.SubElement(device, 'id')
        dev_id.set('extension', config.get('batch_sender_id', '4567AB89012'))
        dev_id.set('root', '2.16.840.1.113883.3.989.2.1.3.13')
    
    def _format_datetime(self, dt: Optional[Any] = None) -> str:
        """Format datetime for XML"""
        if dt is None:
            dt = datetime.now()
        elif isinstance(dt, str):
            return dt.replace('-', '').replace(':', '').replace(' ', '')
        
        return dt.strftime('%Y%m%d%H%M%S-0500')
    
    def _generate_id(self) -> str:
        """Generate unique identifier"""
        return str(uuid.uuid4())
    
    def _prettify_xml(self, root: ET.Element) -> str:
        """Convert XML tree to formatted string"""
        rough_string = ET.tostring(root, encoding='utf-8')
        reparsed = minidom.parseString(rough_string)
        return reparsed.toprettyxml(indent="  ", encoding='utf-8').decode('utf-8')

def read_params(filename : str) -> Dict[str, Any]:
    params = None
    try:
        with open(filename, 'r') as f:
            params = json.load(f)
    except FileNotFoundError:
        print(f'Error: {filename} not found. Please ensure the file exists.')
    except json.JSONDecodeError:
        print(f'Error: Could not decode JSON from {filename}. Check file format.')
    return params

def main():
    parser = argparse.ArgumentParser(description='Generate ICH E2B(R3) XML for FAERS')
    parser.add_argument('--batch', default='reference/batch_config.json', help='Path to batch_config.json')
    parser.add_argument('--case', default='reference/example_case.json', help='Path to case JSON file')
    parser.add_argument('--out', default=None, help='Optional explicit output XML path')
    args = parser.parse_args()

    generator = ICHE2BGenerator()

    batch_config = read_params(args.batch)
    case = read_params(args.case)

    # Generate XML for batch with single case
    xml_output = generator.generate_batch_xml([case], batch_config)

    # Save to file
    if args.out:
        output_filename = args.out
    else:
        output_filename = f'output/{batch_config["batch_id"]}_{case.get("creation_time", datetime.now().strftime("%Y%m%d%H%M%S-0500"))}.xml'
    with open(output_filename, 'w', encoding='utf-8') as f:
        f.write(xml_output)

    print(output_filename)


if __name__ == '__main__':
    main()
