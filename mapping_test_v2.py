
import json
from dealproof.schemas.models import Obligation, Evidence, SourceRef

def validate_mapping(file_path, model_cls, mapping_func):
    with open(file_path, 'r') as f:
        samples = json.load(f)
    
    success = 0
    failed = 0
    for item in samples:
        try:
            model_cls(**mapping_func(item))
            success += 1
        except Exception as e:
            failed += 1
            # print(f"Mapping failed for {item.get('id_contrato', 'unknown')}: {e}")
    return success, failed

# Mappings for Obligation (derived from Agreement context + Item details)
# Note: Obligation is harder to map directly from one API file, but we can test the structure.
def map_obligation(item):
    return {
        'obligation_id': item.get('id_contrato', 'default-id') + '-item',
        'agreement_id': item.get('id_contrato', 'default-id'),
        'source_ref': {'dataset_id': 'jbjy-vk9h', 'source_locator': item.get('id_contrato', 'loc')}
    }

# Mappings for Evidence (from execution_sample.json)
def map_evidence(item):
    # API fields for execution: 'identificador_del_contrato', 'cantidad_recibida', etc.
    return {
        'evidence_id': item.get('identificador_del_contrato', 'ev-0'),
        'agreement_id': item.get('identificador_del_contrato', 'unknown'),
        'event_type': 'receipt', 
        'received_quantity': item.get('cantidad_recibida'),
        'source_ref': {'dataset_id': 'mfmm-jqmq', 'source_locator': item.get('identificador_del_contrato', 'loc')}
    }

success_obl, failed_obl = validate_mapping('/home/ubuntu/dev/dealproof-ai-dev/data/samples/contracts_sample.json', Obligation, map_obligation)
success_ev, failed_ev = validate_mapping('/home/ubuntu/dev/dealproof-ai-dev/data/samples/execution_sample.json', Evidence, map_evidence)

print(f"Obligation Mapping: Success={success_obl}, Failed={failed_obl}")
print(f"Evidence Mapping: Success={success_ev}, Failed={failed_ev}")
