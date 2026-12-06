// newYearDoors (4 Dec 2026): surfaces that a 2-D section leaves out, put back in every cell of a zone as
// area per volume with heat capacity behind it: the house's side (party) walls, and the furniture.
//
// Each selected cell carries a 1-D conduction through its own layers, its room side exchanging heat
// with that cell's air through a film coefficient h, its back adiabatic (a party wall's mid-plane with
// a heated house beyond; a piece of furniture's mid-plane, both faces exposed):
//
//     areaPerVolume <m2/m3>;   h <W/m2K>;   Tinit <K>;
//     layers ( (thickness conductivity rhoCp nCells) ... );   // from the surface inwards
//
// The layers advance once per time step, implicitly, at the first addSup call of the step, from the
// air temperature at the start of the step (the field T then); the heat given to each cell's air over
// the step, av h (node0_new - T_air) W/m3, is the heat the layers lost, so the layers' energy and the
// air's gain balance step by step, and it is held through the PIMPLE correctors. The total is
// registered as <name>Power (W, positive into the air) and the heat stored since Tinit as
// <name>Stored (J). The layer temperatures are volScalarFields <name>L0.. written with the fields and
// read back on a restart (missing: Tinit; non-finite: Tinit, counted and reported).

#include "cellSetOption.H"
#include "addToRunTimeSelectionTable.H"
#include "fvMatrices.H"
#include "volFields.H"
#include "calculatedFvPatchFields.H"
#include "uniformDimensionedFields.H"
#include <cmath>

namespace Foam { namespace fv {

class cellLayers : public cellSetOption
{
    scalar av_, h_, Tinit_;
    List<scalarList> spec_;
    scalarList dx_, k_, rc_;
    PtrList<volScalarField> L_;
    label lastIndex_;
    scalarField su_;
    autoPtr<uniformDimensionedScalarField> power_, stored_;

    scalar storedNow() const
    {
        const scalarField& V = mesh_.V();
        scalar e = 0;
        for (const label i : cells_)
        {
            scalar ec = 0;
            forAll(L_, j) ec += rc_[j]*dx_[j]*(L_[j][i] - Tinit_);
            e += av_*V[i]*ec;
        }
        return returnReduce(e, sumOp<scalar>());
    }

public:
    TypeName("cellLayers");

    cellLayers(const word& name, const word& modelType, const dictionary& dict, const fvMesh& mesh)
    :
        cellSetOption(name, modelType, dict, mesh),
        lastIndex_(-1)
    {
        fieldNames_.resize(1, "h");
        fv::option::resetApplied();
        av_ = coeffs_.get<scalar>("areaPerVolume");
        h_ = coeffs_.get<scalar>("h");
        Tinit_ = coeffs_.get<scalar>("Tinit");
        spec_ = coeffs_.get<List<scalarList>>("layers");
        DynamicList<scalar> dx, k, rc;
        for (const scalarList& s : spec_)
        {
            const label n = label(s[3] + 0.5);
            for (label j = 0; j < n; ++j) { dx.append(s[0]/n); k.append(s[1]); rc.append(s[2]); }
        }
        dx_.transfer(dx); k_.transfer(k); rc_.transfer(rc);
        L_.setSize(dx_.size());
        label readN = 0, bad = 0;
        forAll(L_, j)
        {
            IOobject io(name_ + "L" + Foam::name(j), mesh.time().timeName(), mesh,
                        IOobject::READ_IF_PRESENT, IOobject::AUTO_WRITE, IOobject::REGISTER);
            if (io.typeHeaderOk<volScalarField>(true))
            {
                L_.set(j, new volScalarField(io, mesh));
                ++readN;
                scalarField& f = L_[j].primitiveFieldRef();
                forAll(f, i) if (!std::isfinite(f[i]) || f[i] < 150 || f[i] > 450) { f[i] = Tinit_; ++bad; }
            }
            else
            {
                io.readOpt(IOobject::NO_READ);
                L_.set(j, new volScalarField(io, mesh, dimensionedScalar(dimTemperature, Tinit_),
                                             calculatedFvPatchScalarField::typeName));
            }
        }
        su_.setSize(cells_.size(), 0);
        power_.reset(new uniformDimensionedScalarField(
            IOobject(name_ + "Power", mesh.time().timeName(), mesh, IOobject::NO_READ, IOobject::NO_WRITE, IOobject::REGISTER),
            dimensionedScalar(dimPower, 0)));
        stored_.reset(new uniformDimensionedScalarField(
            IOobject(name_ + "Stored", mesh.time().timeName(), mesh, IOobject::NO_READ, IOobject::NO_WRITE, IOobject::REGISTER),
            dimensionedScalar(dimEnergy, storedNow())));
        Info<< "cellLayers " << name_ << ": " << dx_.size() << " nodes over "
            << returnReduce(cells_.size(), sumOp<label>()) << " cells, " << V_ << " m3, area "
            << av_*V_ << " m2, layers read for " << readN << " of " << L_.size()
            << " nodes (" << returnReduce(bad, sumOp<label>()) << " unusable values reset), stored "
            << stored_->value() << " J" << endl;
    }

    virtual void addSup(const volScalarField& rho, fvMatrix<scalar>& eqn, const label fieldi)
    {
        const Time& time = mesh_.time();
        if (time.timeIndex() != lastIndex_)
        {
            lastIndex_ = time.timeIndex();
            const scalar dt = time.deltaTValue();
            const auto& T = mesh_.lookupObject<volScalarField>("T");
            const scalarField& V = mesh_.V();
            const label n = dx_.size();
            List<scalar> a(n), b(n), c(n), r(n);
            // node 0 to the air: the film and half of node 0
            const scalar g0 = 1/(1/h_ + dx_[0]/2/k_[0]);
            scalar P = 0;
            forAll(cells_, m)
            {
                const label i = cells_[m];
                const scalar Ta = T[i];
                for (label j = 0; j < n; ++j)
                {
                    const scalar em = j ? 1/(dx_[j-1]/2/k_[j-1] + dx_[j]/2/k_[j]) : 0;
                    const scalar ep = j < n-1 ? 1/(dx_[j]/2/k_[j] + dx_[j+1]/2/k_[j+1]) : 0;
                    a[j] = -em; c[j] = -ep;
                    b[j] = rc_[j]*dx_[j]/dt + em + ep;
                    r[j] = rc_[j]*dx_[j]/dt*L_[j][i];
                }
                b[0] += g0; r[0] += g0*Ta;
                for (label j = 1; j < n; ++j) { const scalar f = a[j]/b[j-1]; b[j] -= f*c[j-1]; r[j] -= f*r[j-1]; }
                r[n-1] /= b[n-1];
                for (label j = n-2; j >= 0; --j) r[j] = (r[j] - c[j]*r[j+1])/b[j];
                for (label j = 0; j < n; ++j) L_[j][i] = r[j];
                su_[m] = av_*g0*(r[0] - Ta);
                P += su_[m]*V[i];
            }
            power_->value() = returnReduce(P, sumOp<scalar>());
            stored_->value() = storedNow();
        }
        DimensionedField<scalar, volMesh> Su
        (
            IOobject(name_ + "Su", time.timeName(), mesh_, IOobject::NO_READ, IOobject::NO_WRITE, IOobject::NO_REGISTER),
            mesh_, dimensionedScalar(eqn.dimensions()/dimVolume, Zero)
        );
        forAll(cells_, m) Su[cells_[m]] = su_[m];
        eqn += Su;
    }

    virtual void addSup(fvMatrix<scalar>& eqn, const label fieldi)
    {
        addSup(volScalarField::null(), eqn, fieldi);
    }

    virtual bool read(const dictionary& dict) { return cellSetOption::read(dict); }
};

defineTypeNameAndDebug(cellLayers, 0);
addToRunTimeSelectionTable(option, cellLayers, dictionary);

}}
