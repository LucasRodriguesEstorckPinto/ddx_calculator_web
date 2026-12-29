"use client";

import {
  useEffect,
  useMemo,
  useRef,
  useState,
  type RefObject,
} from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import * as THREE from "three";

export type SurfaceVariant = "ripple" | "saddle";

type SurfaceProps = {
  variant: SurfaceVariant;
};

// z = 1.2 · sin(0.4·r − 1.5t), r = √(x² + y²)
function RippleSurface() {
  const meshRef = useRef<THREE.Mesh>(null);
  const geometry = useMemo(() => new THREE.PlaneGeometry(40, 20, 60, 40), []);

  useFrame((state) => {
    const mesh = meshRef.current;
    if (!mesh) return;

    const time = state.clock.elapsedTime;
    const { pointer, viewport } = state;

    mesh.rotation.x = THREE.MathUtils.lerp(mesh.rotation.x, -1.2 + pointer.y * 0.2, 0.05);
    mesh.rotation.z = THREE.MathUtils.lerp(mesh.rotation.z, -0.2 + pointer.x * 0.2, 0.05);
    mesh.position.x = THREE.MathUtils.lerp(mesh.position.x, pointer.x * viewport.width * 0.05, 0.04);
    mesh.position.y = THREE.MathUtils.lerp(mesh.position.y, -2.5 + pointer.y * 0.3, 0.04);
    mesh.rotation.y = Math.sin(time * 0.1) * 0.05;

    const position = mesh.geometry.attributes.position;
    for (let i = 0; i < position.count; i++) {
      const x = position.getX(i);
      const y = position.getY(i);
      const r = Math.sqrt(x * x + y * y);
      position.setZ(i, Math.sin(r * 0.4 - time * 1.5) * 1.2);
    }
    position.needsUpdate = true;
  });

  return (
    <mesh ref={meshRef} geometry={geometry} rotation={[-1.2, 0, -0.2]} position={[0, -2.5, 0]}>
      <meshBasicMaterial color="#005EB8" wireframe transparent opacity={0.35} />
    </mesh>
  );
}

// z = (x² − y²) / 8
function SaddleSurface() {
  const meshRef = useRef<THREE.Mesh>(null);

  const geometry = useMemo(() => {
    const geo = new THREE.PlaneGeometry(8, 8, 28, 28);
    const position = geo.attributes.position;
    for (let i = 0; i < position.count; i++) {
      const x = position.getX(i);
      const y = position.getY(i);
      position.setZ(i, (x * x - y * y) / 8);
    }
    return geo;
  }, []);

  useFrame((state, delta) => {
    const mesh = meshRef.current;
    if (!mesh) return;

    mesh.rotation.z += delta * 0.12;
    mesh.rotation.x = THREE.MathUtils.lerp(mesh.rotation.x, -1.05 + state.pointer.y * 0.15, 0.05);
  });

  return (
    <mesh ref={meshRef} geometry={geometry} rotation={[-1.05, 0, 0]}>
      <meshBasicMaterial color="#005EB8" wireframe transparent opacity={0.5} />
    </mesh>
  );
}

const CAMERAS: Record<SurfaceVariant, { position: [number, number, number]; fov: number }> = {
  ripple: { position: [0, 2.6, 11], fov: 42 },
  saddle: { position: [0, 1.2, 9], fov: 45 },
};

const MASKS: Record<SurfaceVariant, string> = {
  ripple: "radial-gradient(ellipse 80% 55% at 50% 55%, black 20%, transparent 100%)",
  saddle: "radial-gradient(circle at 50% 50%, black 35%, transparent 72%)",
};

type SurfaceSceneProps = {
  variant?: SurfaceVariant;
  /** Element that drives the pointer tilt, so content layered above the canvas still moves it. */
  eventSource?: RefObject<HTMLElement | null>;
  className?: string;
};

/** Anima só com a cena visível e sem pedido de movimento reduzido. */
function useShouldAnimate(target: RefObject<HTMLElement | null>) {
  const [animate, setAnimate] = useState(false);

  useEffect(() => {
    const element = target.current;
    if (!element) return;

    const motion = window.matchMedia("(prefers-reduced-motion: reduce)");
    let visible = false;
    const update = () => setAnimate(visible && !motion.matches);
    const observer = new IntersectionObserver((entries) => {
      visible = entries[entries.length - 1].isIntersecting;
      update();
    });

    observer.observe(element);
    motion.addEventListener("change", update);
    return () => {
      observer.disconnect();
      motion.removeEventListener("change", update);
    };
  }, [target]);

  return animate;
}

export function SurfaceScene({ variant = "ripple", eventSource, className }: SurfaceSceneProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const animate = useShouldAnimate(containerRef);

  return (
    <div
      ref={containerRef}
      aria-hidden
      className={className ?? "h-full w-full"}
      style={{ WebkitMaskImage: MASKS[variant], maskImage: MASKS[variant] }}
    >
      <Canvas
        frameloop={animate ? "always" : "demand"}
        dpr={[1, 1.5]}
        camera={CAMERAS[variant]}
        gl={{ alpha: true, antialias: true, powerPreference: "high-performance" }}
        style={{ background: "transparent" }}
        eventSource={eventSource as RefObject<HTMLElement> | undefined}
        eventPrefix={eventSource ? "client" : undefined}
        onCreated={({ gl }) => gl.setClearColor(0x000000, 0)}
      >
        <Surface variant={variant} />
      </Canvas>
    </div>
  );
}

function Surface({ variant }: SurfaceProps) {
  return variant === "saddle" ? <SaddleSurface /> : <RippleSurface />;
}
