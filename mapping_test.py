
import json
from dealproof.schemas.models import Agreement, SourceRef

with open('/home/ubuntu/dev/dealproof-ai-dev/data/samples/contracts_sample.json', 'r') as f:
    samples = json.load(f)

success = 0
failed = 0

for item in samples:
    try:
        a = Agreement(
            agreement_id=item.get('id_contrato'),
            process_id=item.get('proceso_de_compra'),
            contract_type=item.get('tipo_de_contrato'),
            status=item.get('estado_contrato'),
            source_ref=SourceRef(
                dataset_id='jbjy-vk9h',
                source_locator=item.get('id_contrato')
            )
        )
        success += 1
    except Exception as e:
        failed += 1
        # print(f"Error: {e}")

print(f"Total: {len(samples)}")
print(f"Success: {success}")
print(f"Failed: {failed}")
