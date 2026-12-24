import http from 'http';
import { BDMS } from "./abogus.js";
const PORT = 3000;
const server = http.createServer((req, res) => {
    // 简单的路由处理
    if (req.method === 'POST' && req.url === '/sign') {
        let body = '';
        req.on('data', chunk => { body += chunk.toString(); });

        req.on('end', () => {
            try {
                const data = JSON.parse(body);
                const { ua, queryParams } = data;
                // console.log(ua, queryParams)

                const bdms = new BDMS();
                const aBogus = bdms.calculateABogus(
                    1, 0, 8, queryParams, "", ua,
                    6241, 6383, "1.0.1.19-fix.01"
                );

                res.writeHead(200, { 'Content-Type': 'application/json' });
                res.end(JSON.stringify({ a_bogus: aBogus }));
            } catch (e) {
                res.writeHead(500);
                res.end(JSON.stringify({ error: e.message }));
            }
        });
    } else {
        res.writeHead(404);
        res.end();
    }
});
server.listen(PORT, () => {
    console.log(`✅ 签名服务已启动: http://localhost:${PORT}/sign`);
});