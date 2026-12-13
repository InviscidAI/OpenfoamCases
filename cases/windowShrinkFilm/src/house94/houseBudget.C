// newYearDoors (4 Dec 2026): the house's heat budget every step, after airingRadiatorValve's airingBudget.
//
//     boxMin (x y z); boxMax (x y z);       // the house's air: cells whose centres lie in the box
//     zones { hall { min (..); max (..); } living { ... } ... }   // mass-mean, min and max T
//     gains  (names of registered W into the air);  losses (registered W out of the air);
//     stores (registered J);  extra (registered W, reported only);
//
// Columns: t, dt; the house air's mass, internal energy Eair = (cv/R) int p dV - cv To m (the internal
// energy above 0 C, never rho cp (T - T0)), kinetic and potential energy; the mass flow each way and
// the enthalpy (cp T flux - cv To flux) and diffusion carried out across the box's faces (doorways,
// undercuts); for every layeredWall patch its heat into the air (W), its stored heat (J) and its back
// loss (W), and the sums; then gains, losses, stores and extra by name; then each zone's T.
// mechOut is the kinetic and potential energy carried out (W). The closure: Eair + Ekin + Epot +
// walls' stored + stores, against the time integral of the radiators' gains - losses - back losses -
// Hout - diffOut - mechOut (cellLayers' gains are transfers out of their own stores).

#include "fvMeshFunctionObject.H"
#include "addToRunTimeSelectionTable.H"
#include "layeredWall.H"
#include "volFields.H"
#include "surfaceFields.H"
#include "surfaceInterpolate.H"
#include "fvcFlux.H"
#include "fvcSnGrad.H"
#include "processorPolyPatch.H"
#include "processorFvPatchFields.H"
#include "calculatedFvPatchFields.H"
#include "turbulentFluidThermoModel.H"
#include "uniformDimensionedFields.H"
#include <fstream>
#include <iomanip>

namespace Foam { namespace functionObjects {

class houseBudget : public fvMeshFunctionObject
{
    point bmin_, bmax_;
    wordList zoneNames_;
    List<point> zmin_, zmax_;
    wordList gains_, losses_, stores_, extra_;
    std::ofstream out_;
    bool header_;

    static bool in(const point& c, const point& a, const point& b)
    {
        return c.x() > a.x() && c.x() < b.x() && c.y() > a.y() && c.y() < b.y();
    }

    scalar reg(const word& n) const
    {
        if (mesh_.foundObject<uniformDimensionedScalarField>(n)) return mesh_.lookupObject<uniformDimensionedScalarField>(n).value();
        return 0;
    }

public:
    TypeName("houseBudget");

    houseBudget(const word& n, const Time& t, const dictionary& d)
    :
        fvMeshFunctionObject(n, t, d), header_(false)
    {
        read(d);
        if (Pstream::master())
        {
            fileName dir = t.globalPath()/"postProcessing"/n;
            mkDir(dir);
            out_.open((dir/("budget_" + t.timeName() + ".csv")).c_str());
            out_ << std::setprecision(14);
        }
    }

    virtual bool read(const dictionary& d)
    {
        fvMeshFunctionObject::read(d);
        bmin_ = d.get<point>("boxMin"); bmax_ = d.get<point>("boxMax");
        const dictionary& z = d.subDict("zones");
        zoneNames_ = z.toc();
        zmin_.setSize(zoneNames_.size()); zmax_.setSize(zoneNames_.size());
        forAll(zoneNames_, k) { zmin_[k] = z.subDict(zoneNames_[k]).get<point>("min"); zmax_[k] = z.subDict(zoneNames_[k]).get<point>("max"); }
        gains_ = d.getOrDefault<wordList>("gains", wordList());
        losses_ = d.getOrDefault<wordList>("losses", wordList());
        stores_ = d.getOrDefault<wordList>("stores", wordList());
        extra_ = d.getOrDefault<wordList>("extra", wordList());
        return true;
    }

    virtual bool execute()
    {
        const auto& T = mesh_.lookupObject<volScalarField>("T");
        const auto& rho = mesh_.lookupObject<volScalarField>("rho");
        const auto& p = mesh_.lookupObject<volScalarField>("p");
        const auto& U = mesh_.lookupObject<volVectorField>("U");
        const auto& phi = mesh_.lookupObject<surfaceScalarField>("phi");
        const auto& turb = mesh_.lookupObject<compressible::turbulenceModel>(turbulenceModel::propertiesName);
        const scalar R = 8314.46261815324/28.96, cp = 1005, cv = cp - R, To = 273.15;
        const vectorField& C = mesh_.C();
        const scalarField& V = mesh_.V();

        volScalarField ind
        (
            IOobject("houseBudgetInd", mesh_.time().timeName(), mesh_, IOobject::NO_READ, IOobject::NO_WRITE, IOobject::NO_REGISTER),
            mesh_, dimensionedScalar(dimless, 0), calculatedFvPatchScalarField::typeName
        );
        scalar m = 0, ip = 0, ek = 0, ep = 0;
        forAll(C, i)
        {
            if (!in(C[i], bmin_, bmax_)) continue;
            ind[i] = 1;
            const scalar dm = rho[i]*V[i];
            m += dm; ip += p[i]*V[i]; ek += 0.5*dm*magSqr(U[i]); ep += dm*9.81*C[i].y();
        }
        ind.correctBoundaryConditions();
        reduce(m, sumOp<scalar>()); reduce(ip, sumOp<scalar>()); reduce(ek, sumOp<scalar>()); reduce(ep, sumOp<scalar>());

        // across the box's faces
        scalar inflow = 0, outflow = 0, hout = 0, diff = 0, mech = 0;
        tmp<surfaceScalarField> tft = fvc::flux(phi, T, "div(phi,h)");
        tmp<surfaceScalarField> tta = fvc::interpolate(turb.alphaEff());
        tmp<surfaceScalarField> tsg = fvc::snGrad(T);
        const surfaceScalarField& ft = tft(); const surfaceScalarField& ta = tta(); const surfaceScalarField& sg = tsg();
        // kinetic and potential energy per kg on the faces, carried by phi (the energy equation has
        // ddt(rho K) + div(phi K) and rho (U & g), so both belong in the budget)
        tmp<surfaceScalarField> tKf = fvc::interpolate(0.5*magSqr(U));
        const surfaceScalarField& Kf = tKf();
        const surfaceVectorField& Cf = mesh_.Cf();
        for (label f = 0; f < mesh_.nInternalFaces(); ++f)
        {
            const label o = mesh_.faceOwner()[f], nb = mesh_.faceNeighbour()[f];
            const bool io = ind[o] > 0.5, inb = ind[nb] > 0.5;
            if (io == inb) continue;
            const scalar s = io ? 1 : -1;      // +1: Sf points out of the box
            const scalar fl = s*phi[f];
            if (fl < 0) inflow -= fl; else outflow += fl;
            hout += s*(cp*ft[f] - cv*To*phi[f]);
            mech += s*phi[f]*(Kf[f] + 9.81*Cf[f].y());
            diff += -s*ta[f]*cp*(T[nb] - T[o])*mesh_.deltaCoeffs()[f]*mesh_.magSf()[f];
        }
        forAll(mesh_.boundaryMesh(), pi)
        {
            const polyPatch& pp = mesh_.boundaryMesh()[pi];
            if (!isA<processorPolyPatch>(pp)) continue;
            const scalarField nbInd(ind.boundaryField()[pi].patchNeighbourField());
            const labelUList& fc = pp.faceCells();
            forAll(fc, k)
            {
                if (!(ind[fc[k]] > 0.5 && nbInd[k] < 0.5)) continue;
                const scalar fl = phi.boundaryField()[pi][k];
                if (fl < 0) inflow -= fl; else outflow += fl;
                hout += cp*ft.boundaryField()[pi][k] - cv*To*fl;
                mech += fl*(Kf.boundaryField()[pi][k] + 9.81*Cf.boundaryField()[pi][k].y());
                diff += -ta.boundaryField()[pi][k]*cp*sg.boundaryField()[pi][k]*mesh_.magSf().boundaryField()[pi][k];
            }
        }
        reduce(inflow, sumOp<scalar>()); reduce(outflow, sumOp<scalar>()); reduce(hout, sumOp<scalar>()); reduce(diff, sumOp<scalar>()); reduce(mech, sumOp<scalar>());

        // the layered surfaces
        DynamicList<word> wn; DynamicList<scalar> wq, ws, wb;
        forAll(T.boundaryField(), pi)
        {
            const auto& tp = T.boundaryField()[pi];
            if (!isA<layeredWallFvPatchScalarField>(tp)) continue;
            const auto& w = refCast<const layeredWallFvPatchScalarField>(tp);
            wn.append(tp.patch().name()); wq.append(w.heatToAir()); ws.append(w.stored()); wb.append(w.backHeat());
        }
        scalar sq = 0, ss = 0, sb = 0; forAll(wq, k) { sq += wq[k]; ss += ws[k]; sb += wb[k]; }

        // the zones
        const label nz = zoneNames_.size();
        scalarField zm(nz, 0), zmt(nz, 0), zlo(nz, GREAT), zhi(nz, -GREAT);
        forAll(C, i)
        {
            for (label k = 0; k < nz; ++k)
            {
                if (!in(C[i], zmin_[k], zmax_[k])) continue;
                const scalar dm = rho[i]*V[i];
                zm[k] += dm; zmt[k] += dm*T[i]; zlo[k] = min(zlo[k], T[i]); zhi[k] = max(zhi[k], T[i]);
            }
        }
        for (label k = 0; k < nz; ++k) { reduce(zm[k], sumOp<scalar>()); reduce(zmt[k], sumOp<scalar>()); reduce(zlo[k], minOp<scalar>()); reduce(zhi[k], maxOp<scalar>()); }

        if (Pstream::master())
        {
            if (!header_)
            {
                out_ << "t,dt,mass,Eair,Ekin,Epot,inflow,outflow,Hout,diffOut,mechOut";
                forAll(wn, k) out_ << ",Q_" << wn[k] << ",E_" << wn[k] << ",B_" << wn[k];
                out_ << ",wallToAir,wallStored,wallBack";
                for (const word& n : gains_) out_ << ",gain_" << n;
                for (const word& n : losses_) out_ << ",loss_" << n;
                for (const word& n : stores_) out_ << ",store_" << n;
                for (const word& n : extra_) out_ << ",x_" << n;
                for (const word& n : zoneNames_) out_ << ",T_" << n << ",Tmin_" << n << ",Tmax_" << n;
                out_ << '\n';
                header_ = true;
            }
            out_ << mesh_.time().value() << ',' << mesh_.time().deltaTValue() << ',' << m << ',' << (cv/R*ip - cv*To*m)
                 << ',' << ek << ',' << ep << ',' << inflow << ',' << outflow << ',' << hout << ',' << diff << ',' << mech;
            forAll(wn, k) out_ << ',' << wq[k] << ',' << ws[k] << ',' << wb[k];
            out_ << ',' << sq << ',' << ss << ',' << sb;
            for (const word& n : gains_) out_ << ',' << reg(n);
            for (const word& n : losses_) out_ << ',' << reg(n);
            for (const word& n : stores_) out_ << ',' << reg(n);
            for (const word& n : extra_) out_ << ',' << reg(n);
            for (label k = 0; k < nz; ++k) out_ << ',' << (zm[k] > 0 ? zmt[k]/zm[k] : 0) << ',' << zlo[k] << ',' << zhi[k];
            out_ << '\n';
            out_.flush();
        }
        return true;
    }

    virtual bool write() { return true; }
};

defineTypeNameAndDebug(houseBudget, 0);
addToRunTimeSelectionTable(functionObject, houseBudget, dictionary);

}}
