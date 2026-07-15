from google import genai
from pydantic import BaseModel, Field
from typing import List, Optional
from time import sleep
import re

with open("resumen_shingeki.txt", "r", encoding="UTF-8") as dox:
    document = dox.read().split("==================================================")

xt = ""
te = 0

for i in document:
    if te == 4:
        xt = xt + i + "\1xd\n"
        te = 0
    else:
        xt = xt + "\n" + i
    te += 1


document = xt.split("\1xd")

api_k = ""

class Triple(BaseModel):
    evidencia: str = Field(description="Fragmento del texto que justifica la relación")
    origen: str = Field(description="Nombre canónico de la entidad origen")
    tipo: str = Field(description="Relación corta en minúsculas_con_guion (ej: aliado_de, familia_de, enemigo_de, nombre_titan_de)")
    destino: str = Field(description="Nombre canónico de la entidad destino")

class Grafo(BaseModel):
    triples: List[Triple]

client = genai.Client(api_key=api_k)

SYS = """
Content //xls//

Eres un experto en análisis de narrativa y construcción de grafos de conocimiento.
Dominio: personajes, facciones, titanes y sus relaciones en Shingeki no Kyojin (Attack on Titan).

OBJETIVO: extraer un grafo DENSO y CONSISTENTE de relaciones entre entidades (personajes, titanes,
facciones, naciones y organizaciones). No te limites a menciones explícitas; infiere también relaciones
implícitas que se sostienen claramente en el texto (ej: dos personajes que combaten juntos repetidamente
son 'aliado_de', aunque nunca se lo digan explícitamente).

ENTIDADES CLAVE A RECONOCER (usa esto para no perder contexto en fragmentos parciales):
- Personajes principales: Eren Yeager, Mikasa Ackerman, Armin Arlert, Levi Ackerman, Erwin Smith,
  Historia Reiss, Reiner Braun, Bertholt Hoover, Annie Leonhart, Zeke Yeager, Hange Zoë.
- Titanes con nombre propio (los Nueve Titanes): Titán de Ataque, Titán Colosal, Titán Acorazado,
  Titán Femenina, Titán Bestia, Titán Mandíbula, Titán Carro, Titán Martillo de Guerra, Titán Fundador.
  Cuando un personaje se transforme o herede uno de estos, usa el tipo 'nombre_titan_de'
  (ej: origen='Titán de Ataque', tipo='nombre_titan_de', destino='Eren Yeager') y enlaza el Titan con su respectivo personaje .

CATEGORÍAS DE RELACIÓN A BUSCAR (no exhaustivo, usa otras si hace falta):
- Lealtad/alianza: aliado_de, leal_a, protege_a
- Conflicto: enemigo_de, rival_de, traicionó_a
- Jerarquía: subordinado_de, lidera_a, mentor_de, discípulo_de, comanda_a
- Parentesco: familia_de, padre_de, hermano_de, cónyuge_de
- Titanes: nombre_titan_de, hereda_titan_de, transmite_titan_a

REGLAS DE ENTIDADES (CRÍTICO PARA EVITAR DUPLICADOS):
1. Asigna a cada entidad UN nombre canónico completo y consistente en TODO el grafo
   (ej: siempre 'Mikasa Ackerman', nunca alternar con 'Mikasa' o 'Ackerman' sola).
2. Resuelve apodos, títulos o formas abreviadas al nombre canónico antes de escribir la tripleta
   (ej: 'Capitán Levi' → 'Levi Ackerman'; 'la Titán Femenina' como persona → nombre real si se revela).
3. Distingue al PERSONAJE de su FORMA TITÁN cuando ambos aparezcan como entidades relevantes
   (ej: 'Eren Yeager' es la persona; 'Titán de Ataque' es el poder/titán que porta).
4. No crees entidades separadas para la misma persona/lugar mencionados de forma distinta.
5. No agarres distritos, SOLO PERSONAJES CANONICOS, necesitamos GRAFOS de relaciones entre personajes, no lugares
6. NO AGARRES entidades, SOLO personajes CANONICOS

RULE:
 - Como ejemplo te di un par de personajes, NO TE CENTRES SOLO EN ELLOS, ten diversidad, dependiendo de el Content que te dí


REGLAS DE EVIDENCIA:
- 'evidencia' debe ser un fragmento corto y verificable del texto original, no un resumen inventado.
- Si una relación es inferida (no textual explícita), indícalo con evidencia = null.

COBERTURA: revisa el chunk completo de principio a fin; no te concentres solo en los primeros párrafos.
Prioriza densidad sobre cautela: ante la duda razonable de si existe una relación, inclúyela.

FORMATO DE SALIDA: Devuelve SOLO JSON válido siguiendo el esquema (sin texto adicional, sin markdown,
sin ```json```). El campo 'tipo' siempre en minúsculas_con_guion_bajo.
"""

def intIa(content):
    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=SYS.replace("//xls//", content),
        config={
            "response_mime_type": "application/json",
            "response_schema": Grafo,
        },
    )

    result = Grafo.model_validate_json(response.text)
    return result

n = 0


def norm(s):
    return re.sub(r'\s+', ' ', str(s).strip())

#for i in document:
#    x = intIa(i)
#    n += 1
#    for triple in x.triples:
#        with open("out.json", "a") as filex:
#            filex.write(str(triple.model_dump_json(indent=2)) + ",")
#    print(n)
#    sleep(2)