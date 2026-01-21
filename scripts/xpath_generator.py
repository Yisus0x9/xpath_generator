import xml.etree.ElementTree as ET
import sys

def get_xpath_from_xml(xml_file, search_text=None, search_class=None, search_resource_id=None):
    """
    Genera XPath absolutos desde un archivo XML de UIAutomator
    
    Args:
        xml_file: Ruta al archivo XML
        search_text: Texto a buscar en el elemento
        search_class: Clase del elemento a buscar
        search_resource_id: Resource ID a buscar
    """
    try:
        tree = ET.parse(xml_file)
        root = tree.getroot()
        
        results = []
        
        def build_xpath(element, path=""):
            """Construye el xpath absoluto de un elemento"""
            parent = path
            tag = element.tag
            
            # Contar hermanos con el mismo tag
            if parent:
                parent_elem = root.find(parent[1:])  # Quitar el primer /
                if parent_elem is not None:
                    siblings = [e for e in parent_elem if e.tag == tag]
                    if len(siblings) > 1:
                        index = siblings.index(element) + 1
                        current_path = f"{parent}/{tag}[{index}]"
                    else:
                        current_path = f"{parent}/{tag}"
                else:
                    current_path = f"{parent}/{tag}"
            else:
                current_path = f"/{tag}"
            
            # Verificar si este elemento coincide con la búsqueda
            text = element.get('text', '')
            class_name = element.get('class', '')
            resource_id = element.get('resource-id', '')
            
            match = True
            if search_text and search_text not in text:
                match = False
            if search_class and search_class != class_name:
                match = False
            if search_resource_id and search_resource_id != resource_id:
                match = False
            
            if match and (search_text or search_class or search_resource_id):
                results.append({
                    'xpath': current_path,
                    'text': text,
                    'class': class_name,
                    'resource-id': resource_id,
                    'clickable': element.get('clickable', 'false'),
                    'bounds': element.get('bounds', '')
                })
            
            # Recursivamente procesar hijos
            for child in element:
                build_xpath(child, current_path)
        
        # Iniciar búsqueda
        build_xpath(root)
        
        return results
    
    except Exception as e:
        print(f"Error al procesar el XML: {e}")
        return []


def find_element_xpath_simple(xml_file, element_index=None):
    """
    Versión simplificada que imprime todos los elementos clickables
    """
    try:
        tree = ET.parse(xml_file)
        root = tree.getroot()
        
        clickable_elements = []
        
        def traverse(element, ancestors=[]):
            """Recorre el árbol y construye xpath para elementos clickables"""
            # Construir xpath paso a paso
            tag = element.tag
            parent_path = '/'.join(ancestors)
            
            # Contar índice entre hermanos
            if ancestors:
                parent_xpath = '/' + '/'.join(ancestors)
                # Encontrar el padre
                parent_elem = root
                for anc in ancestors:
                    found = False
                    for child in parent_elem:
                        if child.tag == anc.split('[')[0]:
                            parent_elem = child
                            found = True
                            break
                    if not found:
                        break
                
                # Contar hermanos del mismo tipo
                siblings = [e for e in parent_elem if e.tag == tag]
                if len(siblings) > 1:
                    idx = list(parent_elem).index(element)
                    same_type_before = len([e for e in list(parent_elem)[:idx] if e.tag == tag])
                    tag = f"{tag}[{same_type_before + 1}]"
            
            current_path = ancestors + [tag]
            xpath = '/' + '/'.join(current_path)
            
            # Guardar si es clickable o tiene texto/resource-id importante
            is_clickable = element.get('clickable') == 'true'
            has_text = element.get('text', '').strip() != ''
            has_resource_id = element.get('resource-id', '').strip() != ''
            
            if is_clickable or has_text or has_resource_id:
                clickable_elements.append({
                    'xpath': xpath,
                    'class': element.get('class', ''),
                    'text': element.get('text', ''),
                    'resource-id': element.get('resource-id', ''),
                    'clickable': element.get('clickable', 'false'),
                    'bounds': element.get('bounds', ''),
                    'hint': element.get('hint', '')
                })
            
            # Recursión
            for child in element:
                traverse(child, current_path)
        
        traverse(root)
        return clickable_elements
    
    except Exception as e:
        print(f"Error: {e}")
        return []


# MODO DE USO
if __name__ == "__main__":
    xml_file = "./xml/login_password.xml"  # Cambia esto por tu archivo XML
    
    print("=" * 80)
    print("GENERADOR DE XPATH DESDE XML DE UIAUTOMATOR")
    print("=" * 80)
    print()
    
    # Opción 1: Buscar por texto
    print("Búsqueda por TEXTO:")
    results = get_xpath_from_xml(xml_file, search_text="SIGUIENTE")
    for r in results:
        print(f"\nXPath: {r['xpath']}")
        print(f"  Text: {r['text']}")
        print(f"  Class: {r['class']}")
        print(f"  Clickable: {r['clickable']}")
    
    print("\n" + "=" * 80)
    
    # Opción 2: Buscar por clase
    print("\nBúsqueda por CLASE (EditText):")
    results = get_xpath_from_xml(xml_file, search_class="android.widget.EditText")
    for r in results:
        print(f"\nXPath: {r['xpath']}")
        print(f"  Hint: {r.get('hint', 'N/A')}")
        print(f"  Class: {r['class']}")
    
    print("\n" + "=" * 80)
    
    # Opción 3: Listar TODOS los elementos clickables
    print("\nTODOS LOS ELEMENTOS INTERACTIVOS:")
    all_elements = find_element_xpath_simple(xml_file)
    
    for i, elem in enumerate(all_elements, 1):
        if elem['clickable'] == 'true' or elem['text']:
            print(f"\n[{i}] {elem['class'].split('.')[-1]}")
            print(f"    XPath: {elem['xpath']}")
            if elem['text']:
                print(f"    Text: {elem['text']}")
            if elem['resource-id']:
                print(f"    ID: {elem['resource-id']}")
            if elem['hint']:
                print(f"    Hint: {elem['hint']}")
    
    print("\n" + "=" * 80)
    print("✅ Proceso completado")
    print("=" * 80)
