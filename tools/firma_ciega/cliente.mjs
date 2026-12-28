// Lo que hara la cabina: cegar y descegar. Protocolo por lineas JSON para la prueba.
import { createInterface } from 'node:readline';
import { RSABSSA } from '@cloudflare/blindrsa-ts';

const suite = RSABSSA.SHA384.PSS.Deterministic();
const lineas = createInterface({ input: process.stdin })[Symbol.asyncIterator]();
const leer = async () => JSON.parse((await lineas.next()).value);
const escribir = (o) => process.stdout.write(JSON.stringify(o) + '\n');
const b64 = (u8) => Buffer.from(u8).toString('base64');
const de64 = (s) => new Uint8Array(Buffer.from(s, 'base64'));

// La cabina recibe clave_publica_pem en POST /cabina/sesiones.
const { clave_publica_pem } = await leer();
const spki = de64(clave_publica_pem.replace(/-----[^-]+-----|\s/g, ''));
const clave = await crypto.subtle.importKey('spki', spki, { name: 'RSA-PSS', hash: 'SHA-384' }, true, ['verify']);
const token = crypto.getRandomValues(new Uint8Array(32));
const mensaje = suite.prepare(token);
const { blindedMsg, inv } = await suite.blind(clave, mensaje);
escribir({ mensaje_cegado: b64(blindedMsg) });
const { firma_cegada } = await leer();
const firma = await suite.finalize(clave, mensaje, de64(firma_cegada), inv); // falla si no verifica
escribir({ token: b64(token), firma: b64(firma) });
process.exit(0);
