import { inject } from "@angular/core";
import { CanActivateFn, Router } from "@angular/router";
import { AuthService } from "./auth.service";
import { map } from "rxjs";

// Codiog que comprueba si el usuario esta loggeado para llevarlo a la ruta de autenticacion
// y que el usuario no navegue por rutas que no deberia
export const authGuard: CanActivateFn = () => {
    
    const auth = inject(AuthService);
    const router = inject(Router);
    
    return auth.initSession().pipe(
        map(() => auth.isLoggedIn() ? true : router.parseUrl('/auth'))
    );
}
