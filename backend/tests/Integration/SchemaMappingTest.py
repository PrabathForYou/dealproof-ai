
import json
from dealproof.schemas.models import Agreement, SourceRef

def test_mapping():
    with open('/home/ubuntu/dev/dealproof-ai-dev/data/samples/contracts_sample.json', 'r') as f:
        samples = json.load(f)
    
    success_count = 0
    fail_count = 0
    
    for item in samples:
        try:
            # Map API fields to Pydantic model
            # Note: This is a simplistic mapping, real mapping needs field translation
            agreement = Agreement(
                agreement_id=item.get('id_contrato'),
                source_ref=SourceRef(
                    dataset_id='jbjy-vk9h',
                    source_locator=item.get('id_contrato')
                )
            )
            success_count += 1
        except Exception as e:
            # print(f"Mapping failed for {item.get('id_contrato')}: {e}")
            fail_count += 1
            
    print(f"Successfully mapped: {success_count}")
    print(f"Failed to map: {fail_count}")

test_mapping()
