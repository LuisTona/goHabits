import { inject } from "@angular/core";
import { CanActivateFn, Router } from "@angular/router";
import { AuthService } from "./auth.service";
import { map } from "rxjs";

// Codigo que comprueba si el usuario esta loggeado para llevarlo a la ruta inicial
// y que el usuario no navegue por rutas que no deberia
export const guestGuard: CanActivateFn = () => {
    
    const auth = inject(AuthService);
    const router = inject(Router);
    
    return auth.initSession().pipe(
        map(() => auth.isLoggedIn() ? router.parseUrl('/home') : true)
    );
}