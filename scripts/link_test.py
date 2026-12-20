import requests
import json

def test_linkage():
    # 1. Fetch 5 closed contracts
    contracts_url = "https://www.datos.gov.co/resource/jbjy-vk9h.json?estado_contrato=Cerrado&$limit=5"
    try:
        contracts = requests.get(contracts_url).json()
        for contract in contracts:
            c_id = contract.get('id_contrato')
            if not c_id: continue
            
            print(f"Testing Contract: {c_id}")
            
            # 2. Query execution API for this ID
            exec_url = f"https://www.datos.gov.co/resource/mfmm-jqmq.json?identificadorcontrato={c_id}"
            execution = requests.get(exec_url).json()
            
            if execution:
                print(f"MATCH FOUND for {c_id}!")
                print(json.dumps(execution[0], indent=2))
            else:
                print(f"No execution data for {c_id}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_linkage()
