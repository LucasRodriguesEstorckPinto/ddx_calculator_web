import { Footer } from "@/components/layout/footer";
import { Header } from "@/components/layout/header";
import { About } from "@/components/sections/about";
import { Example } from "@/components/sections/example";
import { Hero } from "@/components/sections/hero";
import { Operations } from "@/components/sections/operations";

export default function Home() {
  return (
    <>
      <Header />
      <main>
        <Hero />
        <Operations />
        <Example />
        <About />
      </main>
      <Footer />
    </>
  );
}
