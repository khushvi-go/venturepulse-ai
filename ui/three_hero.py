"""
Interactive Three.js 3D AI Neural Network Hero Banner for VenturePulse AI.
Renders a 60fps WebGL icosahedron wireframe and orbiting particle nodes in a bright
light-glass card with graceful CSS fallback when WebGL is disabled.
"""

import streamlit.components.v1 as components


def render_threejs_hero() -> None:
    """Render the interactive Three.js 3D AI Neural Network Hero Banner (height=240)."""
    hero_html = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
      <meta charset="UTF-8" />
      <meta name="viewport" content="width=device-width, initial-scale=1.0" />
      <link rel="preconnect" href="https://fonts.googleapis.com" />
      <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
      <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
      <style>
        * {
          box-sizing: border-box;
          margin: 0;
          padding: 0;
        }
        html, body {
          width: 100%;
          height: 100%;
          overflow: hidden;
          background: transparent;
          font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        }
        .hero-card {
          position: relative;
          width: 100%;
          height: 236px;
          background: linear-gradient(135deg, #EFF6FF 0%, #F5F3FF 100%);
          border: 1px solid #CBD5E1;
          border-radius: 16px;
          overflow: hidden;
          display: flex;
          align-items: center;
          box-shadow: 0 4px 20px -4px rgba(37, 99, 235, 0.12), 0 2px 6px -1px rgba(15, 23, 42, 0.05);
        }
        #webgl-canvas {
          position: absolute;
          inset: 0;
          width: 100%;
          height: 100%;
          display: block;
          z-index: 1;
        }
        /* Subtle left scrim so slate-black typography stays razor-sharp over 3D nodes */
        .hero-scrim {
          position: absolute;
          inset: 0;
          background: linear-gradient(90deg, rgba(239, 246, 255, 0.92) 0%, rgba(239, 246, 255, 0.72) 48%, rgba(245, 243, 255, 0.08) 100%);
          z-index: 2;
          pointer-events: none;
        }
        .hero-content {
          position: relative;
          z-index: 3;
          padding: 28px 36px;
          max-width: 72%;
          pointer-events: none;
        }
        .hero-kicker {
          display: inline-flex;
          align-items: center;
          gap: 8px;
          padding: 4px 12px;
          border-radius: 9999px;
          background: rgba(255, 255, 255, 0.85);
          border: 1px solid #CBD5E1;
          font-size: 11px;
          font-weight: 700;
          letter-spacing: 0.08em;
          text-transform: uppercase;
          color: #2563EB;
          margin-bottom: 12px;
          box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
        }
        .kicker-dot {
          width: 8px;
          height: 8px;
          border-radius: 50%;
          background: #10B981;
          box-shadow: 0 0 8px rgba(16, 185, 129, 0.75);
          animation: pulse-dot 2s ease-in-out infinite;
        }
        @keyframes pulse-dot {
          0%, 100% { transform: scale(1); opacity: 1; }
          50% { transform: scale(1.3); opacity: 0.7; }
        }
        .hero-headline {
          font-size: clamp(20px, 2.5vw, 29px);
          font-weight: 800;
          line-height: 1.2;
          letter-spacing: -0.025em;
          color: #0F172A;
          margin-bottom: 10px;
        }
        .hero-headline .brand-gradient {
          background: linear-gradient(135deg, #2563EB 0%, #7C3AED 100%);
          -webkit-background-clip: text;
          -webkit-text-fill-color: transparent;
        }
        .hero-subline {
          font-size: 13.5px;
          font-weight: 500;
          line-height: 1.5;
          color: #475569;
          max-width: 560px;
        }
        .hero-legend {
          display: flex;
          flex-wrap: wrap;
          gap: 14px;
          margin-top: 12px;
          font-size: 11.5px;
          font-weight: 600;
          color: #334155;
        }
        .legend-item {
          display: inline-flex;
          align-items: center;
          gap: 6px;
        }
        .legend-swatch {
          width: 8px;
          height: 8px;
          border-radius: 50%;
        }

        /* Graceful CSS Fallback when WebGL is disabled or offline */
        .css-fallback {
          display: none;
          position: absolute;
          right: 40px;
          top: 50%;
          transform: translateY(-50%);
          width: 190px;
          height: 190px;
          z-index: 1;
          pointer-events: none;
        }
        .css-fallback.active {
          display: block;
        }
        .orbit-ring {
          position: absolute;
          inset: 0;
          border-radius: 50%;
          border: 1.5px dashed rgba(37, 99, 235, 0.35);
          animation: spin-slow 16s linear infinite;
        }
        .orbit-ring.inner {
          inset: 26px;
          border-color: rgba(124, 58, 237, 0.4);
          border-style: solid;
          animation: spin-reverse 11s linear infinite;
        }
        .orbit-ring.core {
          inset: 58px;
          border-color: rgba(16, 185, 129, 0.5);
          background: radial-gradient(circle, rgba(37, 99, 235, 0.14) 0%, rgba(124, 58, 237, 0.08) 65%, transparent 100%);
          animation: spin-slow 8s linear infinite;
        }
        .orbit-node {
          position: absolute;
          width: 10px;
          height: 10px;
          border-radius: 50%;
          top: -5px;
          left: 50%;
          transform: translateX(-50%);
        }
        @keyframes spin-slow {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }
        @keyframes spin-reverse {
          from { transform: rotate(360deg); }
          to { transform: rotate(0deg); }
        }
        @media (max-width: 680px) {
          .hero-content {
            max-width: 100%;
            padding: 20px 22px;
          }
          .hero-subline {
            font-size: 12.5px;
          }
        }
      </style>
    </head>
    <body>
      <div class="hero-card" id="hero-card">
        <canvas id="webgl-canvas"></canvas>

        <!-- Clean CSS Fallback (shown automatically if WebGL is disabled or Three.js fails to load) -->
        <div class="css-fallback" id="css-fallback" aria-hidden="true">
          <div class="orbit-ring">
            <span class="orbit-node" style="background:#2563EB; box-shadow:0 0 10px #2563EB;"></span>
          </div>
          <div class="orbit-ring inner">
            <span class="orbit-node" style="background:#7C3AED; box-shadow:0 0 10px #7C3AED;"></span>
          </div>
          <div class="orbit-ring core">
            <span class="orbit-node" style="background:#10B981; box-shadow:0 0 10px #10B981;"></span>
          </div>
        </div>

        <div class="hero-scrim"></div>

        <div class="hero-content">
          <div class="hero-kicker">
            <span class="kicker-dot"></span>
            <span>Neural Validation Core Active</span>
          </div>
          <h1 class="hero-headline">
            <span class="brand-gradient">VenturePulse AI</span> — Autonomous Multi-Agent Venture Intelligence
          </h1>
          <p class="hero-subline">
            Real-time DuckDuckGo market sensing, live competitor vulnerability mapping, and investor-grade 3D opportunity scoring.
          </p>
          <div class="hero-legend">
            <span class="legend-item"><span class="legend-swatch" style="background:#2563EB;"></span>Market Demand</span>
            <span class="legend-item"><span class="legend-swatch" style="background:#7C3AED;"></span>Competitor Matrix</span>
            <span class="legend-item"><span class="legend-swatch" style="background:#10B981;"></span>Venture Strategy</span>
          </div>
        </div>
      </div>

      <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
      <script>
        (function () {
          var card = document.getElementById("hero-card");
          var canvas = document.getElementById("webgl-canvas");
          var fallback = document.getElementById("css-fallback");

          function enableFallback() {
            if (canvas) canvas.style.display = "none";
            if (fallback) fallback.classList.add("active");
          }

          if (typeof THREE === "undefined" || !canvas) {
            enableFallback();
            return;
          }

          var gl = null;
          try {
            gl = canvas.getContext("webgl", { alpha: true, antialias: true }) ||
                 canvas.getContext("experimental-webgl", { alpha: true, antialias: true });
          } catch (err) {
            gl = null;
          }

          if (!gl) {
            enableFallback();
            return;
          }

          try {
            var renderer = new THREE.WebGLRenderer({
              canvas: canvas,
              alpha: true,
              antialias: true,
              powerPreference: "high-performance"
            });
            renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));

            var scene = new THREE.Scene();
            var camera = new THREE.PerspectiveCamera(42, card.clientWidth / card.clientHeight, 0.1, 100);
            camera.position.set(0, 0, 5.4);

            var rootGroup = new THREE.Group();
            // Position neural network to the right of the typography on wide screens
            function updateGroupPosition() {
              var w = card.clientWidth || 900;
              rootGroup.position.x = w > 720 ? 1.85 : 0.95;
            }
            updateGroupPosition();
            scene.add(rootGroup);

            // Outer Icosahedron Wireframe (Royal Blue #2563EB)
            var outerGeo = new THREE.IcosahedronGeometry(1.52, 1);
            var outerWireGeo = new THREE.WireframeGeometry(outerGeo);
            var outerMat = new THREE.LineBasicMaterial({
              color: 0x2563EB,
              transparent: true,
              opacity: 0.42
            });
            var outerMesh = new THREE.LineSegments(outerWireGeo, outerMat);
            rootGroup.add(outerMesh);

            // Inner Icosahedron Wireframe (Electric Purple #7C3AED)
            var innerGeo = new THREE.IcosahedronGeometry(0.96, 0);
            var innerWireGeo = new THREE.WireframeGeometry(innerGeo);
            var innerMat = new THREE.LineBasicMaterial({
              color: 0x7C3AED,
              transparent: true,
              opacity: 0.65
            });
            var innerMesh = new THREE.LineSegments(innerWireGeo, innerMat);
            rootGroup.add(innerMesh);

            // Soft glowing sprite texture for particle nodes
            function createGlowTexture(hexColor) {
              var texCanvas = document.createElement("canvas");
              texCanvas.width = 64;
              texCanvas.height = 64;
              var ctx = texCanvas.getContext("2d");
              var grad = ctx.createRadialGradient(32, 32, 2, 32, 32, 30);
              grad.addColorStop(0, "#FFFFFF");
              grad.addColorStop(0.28, hexColor);
              grad.addColorStop(0.65, hexColor + "66");
              grad.addColorStop(1, hexColor + "00");
              ctx.fillStyle = grad;
              ctx.fillRect(0, 0, 64, 64);
              var texture = new THREE.CanvasTexture(texCanvas);
              return texture;
            }

            // Vertex Anchor Nodes on Outer Icosahedron
            var vertexPositions = outerGeo.attributes.position;
            var uniqueVerts = [];
            var seen = {};
            for (var i = 0; i < vertexPositions.count; i++) {
              var vx = vertexPositions.getX(i);
              var vy = vertexPositions.getY(i);
              var vz = vertexPositions.getZ(i);
              var key = vx.toFixed(2) + "," + vy.toFixed(2) + "," + vz.toFixed(2);
              if (!seen[key]) {
                seen[key] = true;
                uniqueVerts.push(vx, vy, vz);
              }
            }
            var vertexCloudGeo = new THREE.BufferGeometry();
            vertexCloudGeo.setAttribute("position", new THREE.Float32BufferAttribute(uniqueVerts, 3));
            var vertexCloudMat = new THREE.PointsMaterial({
              size: 0.22,
              map: createGlowTexture("#2563EB"),
              transparent: true,
              depthWrite: false,
              blending: THREE.NormalBlending
            });
            var vertexCloud = new THREE.Points(vertexCloudGeo, vertexCloudMat);
            outerMesh.add(vertexCloud);

            // Orbiting Glowing Particle Nodes in Royal Blue (#2563EB), Electric Purple (#7C3AED), Emerald Green (#10B981)
            var palette = ["#2563EB", "#7C3AED", "#10B981"];
            var orbitNodes = [];
            var nodeCount = 24;

            for (var n = 0; n < nodeCount; n++) {
              var colorHex = palette[n % palette.length];
              var spriteMat = new THREE.SpriteMaterial({
                map: createGlowTexture(colorHex),
                transparent: true,
                opacity: 0.92,
                depthWrite: false
              });
              var sprite = new THREE.Sprite(spriteMat);
              var baseSize = 0.22 + (n % 3) * 0.07;
              sprite.scale.set(baseSize, baseSize, 1);

              var radius = 1.75 + (n % 5) * 0.19;
              var speed = (0.38 + (n % 4) * 0.14) * (n % 2 === 0 ? 1 : -1);
              var phase = (n / nodeCount) * Math.PI * 2;
              var tiltX = ((n % 7) - 3) * 0.24;
              var tiltZ = ((n % 5) - 2) * 0.22;

              rootGroup.add(sprite);
              orbitNodes.push({
                sprite: sprite,
                radius: radius,
                speed: speed,
                phase: phase,
                tiltX: tiltX,
                tiltZ: tiltZ,
                baseSize: baseSize
              });
            }

            // Mouse interaction state
            var targetMouseX = 0;
            var targetMouseY = 0;
            var currentMouseX = 0;
            var currentMouseY = 0;

            card.addEventListener("mousemove", function (e) {
              var rect = card.getBoundingClientRect();
              var nx = ((e.clientX - rect.left) / rect.width) * 2 - 1;
              var ny = ((e.clientY - rect.top) / rect.height) * 2 - 1;
              targetMouseX = nx;
              targetMouseY = ny;
            });

            card.addEventListener("mouseleave", function () {
              targetMouseX = 0;
              targetMouseY = 0;
            });

            function handleResize() {
              var w = card.clientWidth || 800;
              var h = card.clientHeight || 236;
              renderer.setSize(w, h, false);
              camera.aspect = w / h;
              camera.updateProjectionMatrix();
              updateGroupPosition();
            }
            window.addEventListener("resize", handleResize);
            handleResize();

            var startTime = performance.now();
            function animate(now) {
              requestAnimationFrame(animate);
              var t = (now - startTime) * 0.001;

              // Smooth cursor tilt interpolation
              currentMouseX += (targetMouseX - currentMouseX) * 0.07;
              currentMouseY += (targetMouseY - currentMouseY) * 0.07;

              outerMesh.rotation.y = t * 0.26;
              outerMesh.rotation.x = Math.sin(t * 0.35) * 0.18;

              innerMesh.rotation.y = -t * 0.42;
              innerMesh.rotation.z = t * 0.24;

              // Gentle tilt response to mouse cursor
              rootGroup.rotation.y = currentMouseX * 0.48;
              rootGroup.rotation.x = currentMouseY * 0.32;

              // Update orbiting particle nodes
              for (var k = 0; k < orbitNodes.length; k++) {
                var node = orbitNodes[k];
                var angle = t * node.speed + node.phase;
                var px = Math.cos(angle) * node.radius;
                var pz = Math.sin(angle) * node.radius;
                var py = Math.sin(angle * 1.5 + node.tiltX) * 0.65;

                // Apply subtle per-orbit tilt
                var cosT = Math.cos(node.tiltZ);
                var sinT = Math.sin(node.tiltZ);
                var rx = px * cosT - py * sinT;
                var ry = px * sinT + py * cosT;

                node.sprite.position.set(rx, ry, pz);
                var pulse = node.baseSize * (0.88 + 0.22 * Math.sin(t * 2.5 + node.phase));
                node.sprite.scale.set(pulse, pulse, 1);
              }

              renderer.render(scene, camera);
            }
            requestAnimationFrame(animate);
          } catch (e) {
            enableFallback();
          }
        })();
      </script>
    </body>
    </html>
    """
    components.html(hero_html, height=240)
