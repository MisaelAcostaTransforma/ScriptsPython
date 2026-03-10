-- Procedimiento para insertar un nuevo registro en personaltramites (versión simple)
CREATE OR REPLACE PROCEDURE catalogos.InsertarPersonalTramite(
    IN p_rfc VARCHAR(20),                -- RFC del personal
    IN p_nombre_tramite VARCHAR(200),     -- Nombre del trámite (descripcion)
    IN p_nombre_estatus VARCHAR(50),       -- Nombre del estatus
    IN p_fecha_estatus TIMESTAMP DEFAULT CURRENT_TIMESTAMP, -- Fecha del estatus
    IN p_usuario_alta VARCHAR(15) DEFAULT 'SISTEMA' -- Usuario que da de alta
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_idestatusentidad INTEGER;
    v_idpersonalsistedu INTEGER;
    v_idtramite INTEGER;
    v_max_consecutivo INTEGER;
    v_nuevo_consecutivo INTEGER;
    v_tramite_descripcion VARCHAR(200);
    v_datosrequeridos JSON;
    v_requisitos JSON;
    v_plazas JSON;
BEGIN
    -- 1. Validar que el RFC existe en catalogos.personalsisteducativo
    SELECT idpersonalsistedu INTO v_idpersonalsistedu
    FROM catalogos.personalsisteducativo
    WHERE rfc = p_rfc;
    
    IF v_idpersonalsistedu IS NULL THEN
        RAISE EXCEPTION 'El RFC % no existe en el sistema', p_rfc;
    END IF;
    
    -- 2. Buscar el trámite por su descripción en catalogos.tramites
    -- Si no existe, crearlo
    SELECT idtramite, descripcion INTO v_idtramite, v_tramite_descripcion
    FROM catalogos.tramites
    WHERE LOWER(descripcion) = LOWER(p_nombre_tramite);
    
    IF v_idtramite IS NULL THEN
        -- Obtener el máximo idtramite
        SELECT COALESCE(MAX(idtramite), 0) + 1 INTO v_idtramite
        FROM catalogos.tramites;
        
        -- Insertar nuevo trámite
        INSERT INTO catalogos.tramites (
            idtramite,
            clave,
            descripcion,
            categoria,
            activo,
            idusuarioalta,
            falta
        ) VALUES (
            v_idtramite,
            UPPER(REGEXP_REPLACE(p_nombre_tramite, '[^a-zA-Z0-9]', '_', 'g')),
            p_nombre_tramite,
            'GENERAL',
            true,
            p_usuario_alta,
            CURRENT_TIMESTAMP
        );
        
        v_tramite_descripcion := p_nombre_tramite;
        RAISE NOTICE '✅ Trámite "%" creado con ID: %', p_nombre_tramite, v_idtramite;
    END IF;
    
    -- 3. Obtener el ID del estatus basado en el nombre (identidad = 3)
    SELECT idestatusentidad INTO v_idestatusentidad
    FROM catalogos.estatusentidades
    WHERE LOWER(nombre) = LOWER(p_nombre_estatus)
    AND identidad = 2;
    
    IF v_idestatusentidad IS NULL THEN
        RAISE EXCEPTION 'El estatus "%" no es válido o no tiene identidad = 3', p_nombre_estatus;
    END IF;
    
    -- 4. Calcular el idconsecutivo máximo y autoincrementarlo
    SELECT COALESCE(MAX(idconsecutivo), 0) INTO v_max_consecutivo
    FROM public.personaltramites
    WHERE idpersonalsistedu = v_idpersonalsistedu;
    
    v_nuevo_consecutivo := v_max_consecutivo + 1;
    
    -- 5. Crear los JSON requeridos (vacíos por defecto)
    v_datosrequeridos := json_build_object();
    v_requisitos := json_build_object();
    v_plazas := json_build_object();
    
    -- 6. Insertar en personaltramites (con valores por defecto para campos obligatorios)
    INSERT INTO public.personaltramites (
        idpersonalsistedu,
        idconsecutivo,
        idpersonalsisteduplaza,
        idtramite,
        instrucciones,
        datosrequeridos,
        requisitos,
        idestatusentidad,
        idusuarioalta,
        falta,
        plazas,
        idusuariomodificacion,
        fmodificacion
    ) VALUES (
        v_idpersonalsistedu,
        v_nuevo_consecutivo,
        0, 
        v_idtramite,
        NULL,                  -- Sin instrucciones
        v_datosrequeridos,
        v_requisitos,
        v_idestatusentidad,
        p_usuario_alta,
        p_fecha_estatus,
        v_plazas,
        p_usuario_alta,
        p_fecha_estatus
    );
    
    -- 7. Insertar en personaltramiteshistorico (idconsecutivo siempre 1)
    INSERT INTO public.personaltramiteshistorico (
        idpersonalsistedu,
        idconsecutivo,
        idsecuencia,
        idestatusentidad,
        observaciones,
        idusuario,
        falta,
        datosanteriores
    ) VALUES (
        v_idpersonalsistedu,
        v_nuevo_consecutivo,
        1,  -- Siempre 1 para el primer registro histórico
        v_idestatusentidad,
        NULL,
        p_usuario_alta,
        p_fecha_estatus,
        '{}'
    );
    
    -- Mensaje de éxito
    RAISE NOTICE '==========================================';
    RAISE NOTICE '✅ Registro insertado exitosamente:';
    RAISE NOTICE 'RFC: %', p_rfc;
    RAISE NOTICE 'ID Personal: %', v_idpersonalsistedu;
    RAISE NOTICE 'Trámite: % (ID: %)', v_tramite_descripcion, v_idtramite;
    RAISE NOTICE 'Estatus: % (ID: %)', p_nombre_estatus, v_idestatusentidad;
    RAISE NOTICE 'Consecutivo: %', v_nuevo_consecutivo;
    RAISE NOTICE '==========================================';
    
EXCEPTION
    WHEN OTHERS THEN
        RAISE NOTICE '❌ Error al insertar registro: %', SQLERRM;
        RAISE;
END;
$$;