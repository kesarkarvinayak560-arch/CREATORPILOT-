import Image from "next/image";
import logo from "@/assets/logo.svg";

/** Sign-in and OAuth callback screens: one centred card. */
export function AuthLayout({ children }) {
  return (
    <main className="flex min-h-screen items-center justify-center px-4 py-12">
      <div className="w-full max-w-md">
        <div className="mb-6 flex items-center justify-center gap-2.5">
          <Image src={logo} alt="" width={36} height={36} />
          <span className="font-display text-2xl font-extrabold">CreatorPilot</span>
        </div>
        {children}
      </div>
    </main>
  );
}
