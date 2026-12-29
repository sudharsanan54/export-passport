// Stands in for Netlify in tests: one address, /api signed and forwarded, the rest from Nuxt.
import { createHmac } from 'node:crypto'
import http from 'node:http'

const SECRET = 'local-only-secret-not-used-anywhere-else' // The same as in api/compose.yaml
const encode = (value) => Buffer.from(JSON.stringify(value)).toString('base64url')

function signature() {
  const exp = Math.floor(Date.now() / 1000) + 60
  const body = `${encode({ alg: 'HS256', typ: 'JWT' })}.${encode({ iss: 'Netlify', netlify_id: 'local', exp })}`
  // An invented value for tests, so it is fine in the code.
  // nosemgrep: javascript.lang.security.audit.hardcoded-hmac-key.hardcoded-hmac-key
  return `${body}.${createHmac('sha256', SECRET).update(body).digest('base64url')}`
}

http
  .createServer((request, response) => {
    const api = request.url.startsWith('/api/')
    const headers = { ...request.headers }
    delete headers['x-nf-sign']
    if (api) {
      headers['x-nf-sign'] = signature()
      headers['x-nf-client-connection-ip'] = request.socket.remoteAddress
    }
    const options = { port: api ? 8080 : 3000, method: request.method, path: request.url, headers }
    const onward = http.request(options, (answer) => {
      response.writeHead(answer.statusCode, answer.headers)
      answer.pipe(response)
    })
    onward.on('error', () => response.writeHead(502).end())
    request.pipe(onward)
  })
  .listen(4173)
