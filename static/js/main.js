import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { EXRLoader } from 'three/examples/jsm/loaders/EXRLoader.js';

const container = document.getElementById('canvas-container');
const scene = new THREE.Scene();

// 1. Камера: FOV 25 — это "киношный" зум. Тачка сразу станет массивной.
const camera = new THREE.PerspectiveCamera(25, container.clientWidth / container.clientHeight, 0.1, 1000);
camera.position.set(7, 1.1, 7); // Низкая точка съемки

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
renderer.setSize(container.clientWidth, container.clientHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

// ВКЛЮЧАЕМ ТЕНИ (Shadow Maps)
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap; 

renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;
container.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.05;
controls.maxPolarAngle = Math.PI / 2.1; // Не даем смотреть под пол
controls.target.set(0, 0.5, 0);

// --- HDRI ОКРУЖЕНИЕ ---
const pmremGenerator = new THREE.PMREMGenerator(renderer);
pmremGenerator.compileEquirectangularShader();

new EXRLoader().load(window.hdriUrl, (texture) => {
    const envMap = pmremGenerator.fromEquirectangular(texture).texture;
    scene.background = envMap;
    scene.environment = envMap;
    scene.backgroundBlurriness = 0.03; // Чуть-чуть блюрим фон для объема
    texture.dispose();
    pmremGenerator.dispose();
});

// --- СВЕТ ДЛЯ ТЕНЕЙ (Привязываем к потолку гаража) ---
const ambientLight = new THREE.AmbientLight(0xffffff, 0.2);
scene.add(ambientLight);

const sunLight = new THREE.DirectionalLight(0xffffff, 2.0);
sunLight.position.set(5, 10, 5);
sunLight.castShadow = true;

// Настройка качества тени под машиной
sunLight.shadow.mapSize.width = 2048; 
sunLight.shadow.mapSize.height = 2048;
sunLight.shadow.camera.near = 0.5;
sunLight.shadow.camera.far = 20;
sunLight.shadow.radius = 5; // Мягкость краев тени
scene.add(sunLight);

// --- ПОЛ-НЕВИДИМКА (Ловит только тень) ---
const floorPlane = new THREE.Mesh(
    new THREE.PlaneGeometry(100, 100),
    new THREE.ShadowMaterial({ opacity: 0.5 }) // Пропускает фон, но оставляет тень
);
floorPlane.rotation.x = -Math.PI / 2;
floorPlane.position.y = 0;
floorPlane.receiveShadow = true;
scene.add(floorPlane);

// --- ЗАГРУЗКА МОДЕЛИ ---
const loader = new GLTFLoader();
loader.load(window.modelUrl, (gltf) => {
    const model = gltf.scene;

    model.traverse((child) => {
        if (child.isMesh) {
            child.castShadow = true;
            child.receiveShadow = true;
            
            // Настройка материалов: уходим от "пластика"
            child.material.envMapIntensity = 1.2;
            if (child.name.toLowerCase().includes('body')) {
                child.material.roughness = 0.1; // Лак не должен быть идеальным зеркалом
                child.material.metalness = 0.8;
            }
        }
    });

    const box = new THREE.Box3().setFromObject(model);
    const center = box.getCenter(new THREE.Vector3());
    const size = box.getSize(new THREE.Vector3());
    
    // Масштаб: делаем тачку внушительной
    const scale = 7.0 / Math.max(size.x, size.y, size.z);
    model.scale.setScalar(scale);
    
    model.position.x = -center.x * scale;
    model.position.z = -center.z * scale;
    
    // САМЫЙ ВАЖНЫЙ МОМЕНТ: сажаем колеса ровно на плоскость тени
    model.position.y = -box.min.y * scale; 

    scene.add(model);
});

function animate() {
    requestAnimationFrame(animate);
    controls.update();
    renderer.render(scene, camera);
}
animate();

window.addEventListener('resize', () => {
    renderer.setSize(container.clientWidth, container.clientHeight);
    camera.aspect = container.clientWidth / container.clientHeight;
    camera.updateProjectionMatrix();
}); 