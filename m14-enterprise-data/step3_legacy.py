"""Step 3. Legacy systems: a mainframe fixed-width file and a SOAP-style XML service, wrapped as clean tools.
The agent never sees the mess; it calls get_balance(customer_id) and gets JSON."""
import json, os
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
LAYOUT = [("id", 0, 8), ("name", 8, 28), ("balance_paise", 28, 40), ("status", 40, 41)]     # from the customer's copybook


def read_fixed_width(path):
    out = []
    for line in open(path):
        rec = {k: line[a:b].strip() for k, a, b in LAYOUT}
        rec["balance_rupees"] = int(rec.pop("balance_paise")) / 100
        rec["status"] = {"A": "active", "C": "closed"}.get(rec["status"], "unknown")
        out.append(rec)
    return out


SOAP = """<?xml version="1.0"?><soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
<soap:Body><GetCustomerResponse xmlns="urn:legacy-crm"><Customer><Id>C-02</Id><Tier>GOLD</Tier>
<OpenTickets>2</OpenTickets></Customer></GetCustomerResponse></soap:Body></soap:Envelope>"""


def parse_soap(xml_text):
    ns = {"s": "http://schemas.xmlsoap.org/soap/envelope/", "c": "urn:legacy-crm"}
    c = ET.fromstring(xml_text).find("s:Body/c:GetCustomerResponse/c:Customer", ns)
    return {"id": c.findtext("c:Id", namespaces=ns), "tier": c.findtext("c:Tier", namespaces=ns).lower(),
            "open_tickets": int(c.findtext("c:OpenTickets", namespaces=ns))}


recs = read_fixed_width(os.path.join(HERE, "data", "mainframe.dat"))
print("raw line:  ", repr(open(os.path.join(HERE, "data", "mainframe.dat")).readline()))
print("as a tool: ", json.dumps(recs[0]))
print("\nSOAP reply as a tool:", json.dumps(parse_soap(SOAP)))
print("""
Rules for legacy wrappers: get the record layout from the owner (a COBOL copybook, a WSDL), never guess it from
samples; convert units at the edge (paise to rupees, codes to words); and make the tool read-only unless the
customer's own team owns the write path. Parse XML with a library that refuses external entities (defusedxml)
when the source isn't fully trusted.""")
